"""Provider-specific adapters for isolated sandbox only. No public routes or automatic calls.
Caller must own the trusted order, use a dedicated test merchant/project, and manage durable leases.
"""
import base64
import hashlib
import hmac
import json
import os
import re
from dataclasses import dataclass
from urllib.parse import urlsplit, quote
import httpx

class ProviderError(RuntimeError):
    pass

def require(condition, message="Provider response could not be verified"):
    if not condition:
        raise ProviderError(message)

def origin(url,scheme,cloud=False):
    try:
        u=urlsplit(url)
        require(u.scheme==scheme and bool(u.hostname) and not u.username and not u.password and
                u.path in ("","/") and not u.query and not u.fragment and u.port in (None,443),"Invalid origin")
        require(not cloud or (u.hostname.endswith(".livekit.cloud") and len(u.hostname.split("."))>=3),"LiveKit Cloud required")
        return scheme+"://"+u.hostname
    except ValueError as e:
        raise ProviderError("Invalid origin") from e

def request(client,method,url,**kwargs):
    # Fail closed on redirect, malformed, ambiguous or unsuccessful response.
    try:
        r=client.request(method,url,follow_redirects=False,timeout=5.0,**kwargs)
        require(200<=r.status_code<300,"Provider request failed; reconcile before retry")
        require(len(r.content)<=1000000,"Provider response too large")
        data=r.json()
        require(isinstance(data,dict))
        return data
    except (httpx.HTTPError,ValueError) as e:
        raise ProviderError("Provider request uncertain; reconcile before retry") from e

def jwt(key,secret,claims):
    def enc(b):return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")
    p=enc(b'{"alg":"HS256","typ":"JWT"}')+"."+enc(json.dumps({"iss":key,**claims},separators=(",",":")).encode())
    return p+"."+enc(hmac.new(secret.encode(),p.encode(),hashlib.sha256).digest())

@dataclass(frozen=True)
class Lease:
    room:str
    sub:str
    role:str
    mode:str
    lease_until:int
    session_end:int

    @classmethod
    def validated(cls,data,now):
        require(isinstance(data,dict))
        require(all(isinstance(data.get(k),str) and re.fullmatch(r"[a-f0-9]{64}",data[k]) for k in ("room","sub")))
        require(data.get("role") in ("lawyer","client") and data.get("mode") in ("audio","video"))
        require(type(data.get("lease_until")) is int and type(data.get("session_end")) is int)
        require(now<data["lease_until"]<=min(now+15,data["session_end"]) and data["session_end"]<=now+2400)
        return cls(**{k:data[k] for k in cls.__dataclass_fields__})

class LiveKitSandbox:
    def __init__(self,client,*,ws_url,key,secret,enabled=False):
        require(enabled is True,"LiveKit sandbox disabled")
        self.ws_url=origin(ws_url,"wss",cloud=True)
        self.https_url=self.ws_url.replace("wss://","https://",1)
        require(isinstance(key,str) and bool(key) and isinstance(secret,str) and len(secret)>=32,"Sandbox credentials required")
        self.client,self.key,self.secret=client,key,secret

    def join_token(self,lease,now):
        # JWT expiration limits new joins; it does NOT terminate an existing call.
        require(isinstance(lease,Lease))
        lease=Lease.validated(vars(lease),now)
        sources=["microphone"] if lease.mode=="audio" else ["microphone","camera"]
        return jwt(self.key,self.secret,{"sub":lease.sub,"nbf":now,"exp":lease.lease_until,
            "video":{"room":lease.room,"roomJoin":True,"canPublish":True,"canSubscribe":True,
                     "canPublishData":False,"canPublishSources":sources,"canUpdateOwnMetadata":False,
                     "roomRecord":False,"roomAdmin":False,"roomCreate":False}})

    def disconnect(self,lease,now):
        require(isinstance(lease,Lease) and all(re.fullmatch(r"[a-f0-9]{64}",v) for v in (lease.room,lease.sub)))
        admin=jwt(self.key,self.secret,{"nbf":now,"exp":now+30,"video":{"room":lease.room,"roomAdmin":True}})
        # Cloud RemoveParticipant also revokes the old access token. An unsuccessful call
        # is uncertain: retain a durable retry and alert, never mark revocation complete.
        request(self.client,"POST",self.https_url+"/twirp/livekit.RoomService/RemoveParticipant",
                headers={"Authorization":"Bearer "+admin,"Content-Type":"application/json"},
                json={"room":lease.room,"identity":lease.sub,"revoke_token_ts":now})
        return True

class GatewayAuthority:
    """Backend-only authenticated client for existing v1.7 redemption and heartbeat."""
    def __init__(self,client,*,app_origin,secret):
        self.base=origin(app_origin,"https")
        require(isinstance(secret,str) and len(secret)>=32,"Backend secret required")
        self.client,self.secret=client,secret
    def _call(self,action,assertion,now):
        require(action in ("redeem","heartbeat") and isinstance(assertion,str) and 40<=len(assertion)<=4096)
        data=request(self.client,"POST",self.base+"/api/lawsearch/gateway/"+action,
                     headers={"Authorization":"Bearer "+self.secret},json={"assertion":assertion})
        return Lease.validated(data,now)
    def redeem(self,assertion,now):
        return self._call("redeem",assertion,now)
    def heartbeat(self,assertion,now):
        return self._call("heartbeat",assertion,now)

def join_sandbox(authority,media,assertion,now):
    lease=authority.redeem(assertion,now)
    # Gateway MUST persist the lease and install an independent revocation watchdog
    # before delivering this token to a browser. No endpoint here exposes it.
    return lease,media.join_token(lease,now)

def renew_or_disconnect(authority,media,assertion,previous,now):
    # Expired leases are not renewed. An API failure or changed scope requires
    # provider-side removal; a removal failure propagates for durable retry.
    try:
        require(now<previous.lease_until)
        updated=authority.heartbeat(assertion,now)
        require((updated.room,updated.sub,updated.role,updated.mode,updated.session_end)==
                (previous.room,previous.sub,previous.role,previous.mode,previous.session_end))
        return updated
    except ProviderError:
        media.disconnect(previous,now)
        return None

@dataclass(frozen=True)
class TestOrder:
    order_id:str
    merchant_id:str
    amount:int
    payment_key:str
    def validate(self):
        require(isinstance(self.order_id,str) and re.fullmatch(r"[A-Za-z0-9_=-]{6,64}",self.order_id))
        require(isinstance(self.merchant_id,str) and 1<=len(self.merchant_id)<=64)
        require(type(self.amount) is int and 0<self.amount<=1000000,"Test amount invalid")
        require(isinstance(self.payment_key,str) and 1<=len(self.payment_key)<=200 and not any(ord(c)<33 for c in self.payment_key))
        return self

class TossSandbox:
    """Test secret keys only. No live charge, settlement, webhook or browser route."""
    base="https://api.tosspayments.com/v1/payments"
    def __init__(self,client,*,secret,enabled=False):
        require(enabled is True and isinstance(secret,str) and secret.startswith(("test_sk_","test_gsk_")) and len(secret)>=20,"Toss test key required")
        self.client=client
        self.auth="Basic "+base64.b64encode((secret+":").encode()).decode("ascii")
    def _request(self,method,path,body=None,operation_id=None):
        headers={"Authorization":self.auth,"Content-Type":"application/json"}
        if method=="POST":
            require(isinstance(operation_id,str) and re.fullmatch(r"[a-zA-Z0-9_-]{16,128}",operation_id),"Persistent operation ID required")
            headers["Idempotency-Key"]=operation_id
        kwargs={"headers":headers}
        if body is not None:kwargs["json"]=body
        return request(self.client,method,self.base+path,**kwargs)
    def _verify(self,order,result):
        order.validate()
        require(result.get("orderId")==order.order_id and result.get("paymentKey")==order.payment_key
                and result.get("mId")==order.merchant_id and result.get("currency")=="KRW"
                and type(result.get("totalAmount")) is int and result["totalAmount"]==order.amount)
        balance=result.get("balanceAmount");state=result.get("status")
        require(type(balance) is int and 0<=balance<=order.amount)
        require((state=="DONE" and balance==order.amount) or (state=="PARTIAL_CANCELED" and 0<balance<order.amount)
                or (state=="CANCELED" and balance==0),"Unconfirmed payment state")
        # Return only normalized non-sensitive fields; never raw card/customer payload.
        return {"order_id":order.order_id,"status":state,"amount":order.amount,"balance":balance}
    def lookup(self,order):
        order.validate()
        return self._verify(order,self._request("GET","/"+quote(order.payment_key,safe="")))
    def confirm(self,order,operation_id):
        order.validate()
        r=self._verify(order,self._request("POST","/confirm",{"paymentKey":order.payment_key,"orderId":order.order_id,"amount":order.amount},operation_id))
        require(r["status"]=="DONE","Payment not confirmed")
        return r
    def cancel(self,order,amount,operation_id):
        # A durable caller must reserve the refund operation and record its prior
        # balance; on ambiguous response use lookup before any new operation.
        order.validate()
        require(type(amount) is int and 0<amount<=order.amount,"Refund amount invalid")
        before=self.lookup(order)
        require(before["status"] in ("DONE","PARTIAL_CANCELED") and amount<=before["balance"],"Refund exceeds available balance")
        result=self._verify(order,self._request("POST","/"+quote(order.payment_key,safe="")+"/cancel",
              {"cancelReason":"LAWSEARCH sandbox validation","cancelAmount":amount},operation_id))
        require(result["balance"]==before["balance"]-amount and result["status"] in ("PARTIAL_CANCELED","CANCELED"),
                "Refund response uncertain; reconcile")
        return result
