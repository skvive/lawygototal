import base64,json
import httpx,pytest
from lawsearch_provider_sandbox import (ProviderError,Lease,LiveKitSandbox,GatewayAuthority,join_sandbox,renew_or_disconnect,TestOrder,TossSandbox)
ROOM="a"*64;SUB="b"*64
def lease(now=1000,mode="audio"):
    return {"room":ROOM,"sub":SUB,"role":"client","mode":mode,"lease_until":now+15,"session_end":1600}
def claims(token):
    p=token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(p+"="*((-len(p))%4)))
def test_livekit_provider_contract():
    calls=[]
    def handler(req):
        calls.append(req)
        if req.url.path.endswith("/redeem"):return httpx.Response(200,json=lease())
        if req.url.path.endswith("/heartbeat"):return httpx.Response(404,json={})
        if req.url.path.endswith("/RemoveParticipant"):return httpx.Response(200,json={})
        raise AssertionError(req.url.path)
    with httpx.Client(transport=httpx.MockTransport(handler)) as c:
        with pytest.raises(ProviderError):LiveKitSandbox(c,ws_url="wss://test.livekit.cloud",key="test",secret="x"*32)
        with pytest.raises(ProviderError):LiveKitSandbox(c,ws_url="wss://test.livekit.cloud.evil.invalid",key="test",secret="x"*32,enabled=True)
        media=LiveKitSandbox(c,ws_url="wss://test.livekit.cloud",key="test",secret="x"*32,enabled=True)
        auth=GatewayAuthority(c,app_origin="https://lawsearch.example.invalid",secret="y"*32)
        l,token=join_sandbox(auth,media,"s"*100,1000)
        t=claims(token)
        assert t["sub"]==SUB and t["exp"]==1015 and t["video"]["room"]==ROOM
        assert t["video"]["canPublishSources"]==["microphone"] and not t["video"]["canPublishData"] and not t["video"]["roomAdmin"]
        assert claims(media.join_token(Lease.validated(lease(mode="video"),1000),1000))["video"]["canPublishSources"]==["microphone","camera"]
        assert calls[0].headers["authorization"]=="Bearer "+"y"*32
        assert renew_or_disconnect(auth,media,"s"*100,l,1005) is None
        assert json.loads(calls[-1].content)=={"room":ROOM,"identity":SUB,"revoke_token_ts":1005}
        assert claims(calls[-1].headers["authorization"].split()[1])["video"]=={"room":ROOM,"roomAdmin":True}
        assert renew_or_disconnect(auth,media,"s"*100,l,1015) is None
        with pytest.raises(ProviderError):Lease.validated({**lease(),"lease_until":1016},1000)

def test_gateway_uncertain_disconnect_propagates():
    def handler(req):return httpx.Response(503,json={})
    with httpx.Client(transport=httpx.MockTransport(handler)) as c:
        a=GatewayAuthority(c,app_origin="https://lawsearch.example.invalid",secret="y"*32)
        m=LiveKitSandbox(c,ws_url="wss://test.livekit.cloud",key="test",secret="x"*32,enabled=True)
        with pytest.raises(ProviderError):renew_or_disconnect(a,m,"s"*100,Lease.validated(lease(),1000),1005)

def test_toss_confirm_lookup_partial_and_full_refund():
    order=TestOrder("qa-order-001","qa-mid",25000,"qa-key")
    calls=[];balance=25000
    def handler(req):
        nonlocal balance
        calls.append(req)
        assert req.url.host=="api.tosspayments.com"
        if req.method=="POST":
            assert req.headers["idempotency-key"].startswith("qa-operation-")
            body=json.loads(req.content)
            if req.url.path.endswith("/confirm"):assert body=={"paymentKey":"qa-key","orderId":"qa-order-001","amount":25000}
            elif req.url.path.endswith("/cancel"):balance-=body["cancelAmount"]
        return httpx.Response(200,json={"orderId":order.order_id,"paymentKey":order.payment_key,"mId":order.merchant_id,
            "currency":"KRW","totalAmount":25000,"balanceAmount":balance,
            "status":"DONE" if balance==25000 else ("PARTIAL_CANCELED" if balance else "CANCELED"),
            "card":{"number":"must-not-return"}})
    with httpx.Client(transport=httpx.MockTransport(handler)) as c:
        with pytest.raises(ProviderError):TossSandbox(c,secret="live_sk_"+"x"*32,enabled=True)
        with pytest.raises(ProviderError):TossSandbox(c,secret="test_sk_"+"x"*32)
        pg=TossSandbox(c,secret="test_sk_"+"x"*32,enabled=True)
        assert pg.confirm(order,"qa-operation-0001")=={"order_id":"qa-order-001","status":"DONE","amount":25000,"balance":25000}
        assert pg.cancel(order,5000,"qa-operation-0002")["balance"]==20000
        with pytest.raises(ProviderError):pg.cancel(order,21000,"qa-operation-0003")
        assert pg.cancel(order,20000,"qa-operation-0004")["status"]=="CANCELED"
        assert pg.lookup(order)["balance"]==0
        assert calls[0].headers["authorization"].startswith("Basic ")

def test_toss_reject_wrong_amount_merchant_and_redirect():
    order=TestOrder("qa-order-001","qa-mid",25000,"qa-key")
    base={"orderId":order.order_id,"paymentKey":order.payment_key,"mId":order.merchant_id,"currency":"KRW","totalAmount":25000,"balanceAmount":25000,"status":"DONE"}
    for response in [httpx.Response(302,headers={"Location":"https://evil.invalid"}),
                     httpx.Response(200,json={**base,"totalAmount":1}),
                     httpx.Response(200,json={**base,"mId":"other"}),
                     httpx.Response(200,json={**base,"status":"WAITING_FOR_DEPOSIT"})]:
        with httpx.Client(transport=httpx.MockTransport(lambda _:response)) as c:
            pg=TossSandbox(c,secret="test_sk_"+"x"*32,enabled=True)
            with pytest.raises(ProviderError):pg.lookup(order)
