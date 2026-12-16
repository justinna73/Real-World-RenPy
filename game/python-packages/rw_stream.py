"""Read OpenAI Responses API text events. No state or transport credentials."""
from http.client import HTTPException
import json


# Error messages and headers may quote request data. Only recognized diagnostic
# codes are allowed through to the game, never the original message or payload.
_CODES = frozenset((
    'insufficient_quota', 'billing_hard_limit_reached', 'rate_limit_exceeded',
    'rate_limit_error', 'slow_down', 'credit_balance_exhausted',
    'organization_spend_limit_exceeded', 'project_spend_limit_exceeded',
    'api_key_spend_limit_exceeded', 'organization_usage_limit_exceeded',
    'model_not_found', 'invalid_api_key', 'server_error', 'content_filter',
    'invalid_request_error', 'context_length_exceeded', 'max_output_tokens',
))


def _failure(code, problem=None):
    if isinstance(problem,dict):
        for field in ('code','type'):
            value=problem.get(field)
            if isinstance(value,str) and value in _CODES:
                code=value
                break
    return {'status':'failed','error':{'code':code}}


def _lines(response):
    # HTTPResponse yields complete byte lines. Buffer incomplete chunks too,
    # decoding only after the line ends so a split Hangul syllable stays intact.
    buf=bytearray()
    first=True
    for chunk in response:
        if not isinstance(chunk,(bytes,bytearray)):
            raise ValueError
        if not chunk:  # also allow iterators representing blank lines as b''
            chunk=b'\n\n'
        start=0
        while True:
            end=chunk.find(b'\n',start)
            buf.extend(chunk[start:] if end<0 else chunk[start:end])
            if len(buf)>4*1024*1024:
                raise ValueError
            if end<0:
                break
            yield buf.rstrip(b'\r').decode('utf-8-sig' if first else 'utf-8')
            first=False
            buf.clear()
            start=end+1
    if buf:
        yield buf.rstrip(b'\r').decode('utf-8-sig' if first else 'utf-8')
    yield ''


def _events(response):
    name=''
    fields=[]
    for line in _lines(response):
        if not line:
            if fields:
                data='\n'.join(fields)
                if data.strip()=='[DONE]':
                    yield 'done',{}
                    return
                payload=json.loads(data)
                if not isinstance(payload,dict):
                    raise ValueError
                yield payload.get('type') or name,payload
            name=''
            fields=[]
            continue
        field,_,value=line.partition(':')
        if value.startswith(' '):
            value=value[1:]
        if field=='event':
            name=value
        elif field=='data':
            fields.append(value)


def _finish(response,parts,incomplete):
    if not isinstance(response,dict):
        return _failure('stream_invalid')
    if response.get('error') or response.get('status') in ('failed','cancelled','canceled'):
        return _failure('stream_failed',response.get('error'))
    if incomplete or response.get('status')=='incomplete':
        details=response.get('incomplete_details') or {}
        if not isinstance(details,dict) or details.get('reason') not in (None,'max_output_tokens'):
            return _failure('stream_incomplete',{'code':details.get('reason')} if isinstance(details,dict) else None)
        response['status']='incomplete'

    # Never append deltas on top of a final response containing the same text.
    output=response.get('output') or []
    if not isinstance(output,list):
        return _failure('stream_invalid')
    for item in output:
        if not isinstance(item,dict):
            return _failure('stream_invalid')
        for part in item.get('content') or []:
            if isinstance(part,dict) and part.get('type')=='output_text' and part.get('text'):
                if not isinstance(part['text'],str):
                    return _failure('stream_invalid')
                return response
    if not parts and isinstance(response.get('output_text'),str):
        parts[(0,0)]=[response['output_text']]
    messages={}
    for (index,_),fragments in sorted(parts.items()):
        text=''.join(fragments)
        if text:
            messages.setdefault(index,[]).append({'type':'output_text','text':text})
    response['output']=output+[{'type':'message','role':'assistant','content':content}
                               for content in messages.values()]
    return response


def read(response,emit):
    """Forward only text deltas, returning a Responses object or a safe error.

    The caller owns the connection. InterruptedError from emit cancels reading.
    A server-declared token limit can be continued; abrupt EOF is not success.
    """
    parts={}
    try:
        for kind,event in _events(response):
            if kind in ('error','response.error','response.failed','response.cancelled'):
                nested=event.get('response')
                problem=nested.get('error') if isinstance(nested,dict) else event.get('error')
                return _failure('stream_failed',problem or event)
            if kind in ('response.completed','response.incomplete'):
                final=event.get('response',{})
                return _finish(final,parts,kind=='response.incomplete')
            if kind=='done':
                return _finish({'status':'completed'},parts,False) if parts else _failure('stream_interrupted')
            if kind not in ('response.output_text.delta','response.output_text.done'):
                continue
            key=event.get('output_index',0),event.get('content_index',0)
            if not all(type(index) is int and index>=0 for index in key):
                return _failure('stream_invalid')
            if kind=='response.output_text.done':
                if isinstance(event.get('text'),str) and event['text']:
                    parts[key]=[event['text']]
                continue
            text=event.get('delta')
            if not isinstance(text,str):
                return _failure('stream_invalid')
            parts.setdefault(key,[]).append(text)
            emit(text)
    except InterruptedError:
        raise
    except (OSError,HTTPException):
        return _failure('stream_interrupted')
    except (ValueError,TypeError,RecursionError):
        return _failure('stream_invalid')
    return _failure('stream_interrupted')
