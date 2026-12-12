"""Offline payment security contract. No network, card data or money movement."""
import hashlib,hmac,json
def verify_event(raw,signature,timestamp,secret,now):
    if type(timestamp) is not int or abs(now-timestamp)>300 or len(raw)>65536 or len(secret)<32:return None
    expected=hmac.new(secret,str(timestamp).encode()+b'.'+raw,hashlib.sha256).hexdigest()
    if not isinstance(signature,str) or not hmac.compare_digest(expected,signature):return None
    try:
        event=json.loads(raw)
        if not isinstance(event,dict):return None
        if set(event)!={'event_id','payment_id','merchant_id','amount','currency','state'}:return None
        if any(not isinstance(event[x],str) or not 1<=len(event[x])<=128 for x in ('event_id','payment_id','merchant_id')):return None
        if type(event['amount']) is not int or event['amount']<=0 or event['currency']!='KRW' or event['state'] not in ('paid','refunded'):return None
        return event
    except (ValueError,TypeError):return None

def reconcile(event,order,seen):
    """A pure reference state transition; a real PSP requires atomic persistent event dedup."""
    if not event:return 'reject'
    if any(event[k]!=order[k] for k in ('payment_id','merchant_id','amount','currency')):return 'reject'
    if event['event_id'] in seen:return 'duplicate'
    if (order['state'],event['state']) not in (('pending','paid'),('paid','refunded')):return 'reject'
    return event['state']
