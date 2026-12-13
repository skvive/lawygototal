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

class ReferenceReject(Exception):
    pass

def record_reference_event(db,tenant,raw,signature,timestamp,secret,now):
    """Offline reference ledger. Owns the transaction; never call inside another transaction.
    No checkout, PSP verification protocol, payout, partial refunds or external calls.
    Tenant and secret must be supplied by a trusted test caller, never a browser.
    """
    event=verify_event(raw,signature,timestamp,secret,now)
    if not event:return 'reject'
    payment=event['payment_id'];merchant=event['merchant_id'];eid=event['event_id']
    fingerprint=hashlib.sha256(json.dumps(event,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    db.execute('BEGIN IMMEDIATE')
    try:
        old=db.execute("""SELECT payment_id,payload_hash FROM ls_payment_reference_events
           WHERE tenant=? AND merchant_id=? AND event_id=?""",(tenant,merchant,eid)).fetchone()
        if old:
            if old['payment_id']!=payment or old['payload_hash']!=fingerprint:raise ReferenceReject()
            db.commit();return 'duplicate'
        order=db.execute("""SELECT payment_id,merchant_id,amount,currency,state FROM ls_payment_reference_orders
           WHERE tenant=? AND payment_id=?""",(tenant,payment)).fetchone()
        if not order or reconcile(event,order,set())=='reject':raise ReferenceReject()
        inserted=db.execute("""INSERT INTO ls_payment_reference_events
           (tenant,merchant_id,event_id,payment_id,payload_hash,state,received_at)
           VALUES(?,?,?,?,?,?,?) ON CONFLICT DO NOTHING RETURNING event_id""",
           (tenant,merchant,eid,payment,fingerprint,event['state'],now)).fetchone()
        if not inserted:
            old=db.execute("""SELECT payment_id,payload_hash FROM ls_payment_reference_events
              WHERE tenant=? AND merchant_id=? AND event_id=?""",(tenant,merchant,eid)).fetchone()
            if not old or old['payment_id']!=payment or old['payload_hash']!=fingerprint:raise ReferenceReject()
            db.commit();return 'duplicate'
        previous='pending' if event['state']=='paid' else 'paid'
        updated=db.execute("""UPDATE ls_payment_reference_orders SET state=?,updated_at=?
           WHERE tenant=? AND payment_id=? AND merchant_id=? AND amount=? AND currency=? AND state=?
           RETURNING payment_id""",(event['state'],now,tenant,payment,merchant,event['amount'],event['currency'],previous)).fetchone()
        if not updated:raise ReferenceReject()
        db.commit();return event['state']
    except ReferenceReject:
        db.rollback();return 'reject'
    except BaseException:
        db.rollback();raise
