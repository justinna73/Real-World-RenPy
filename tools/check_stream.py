"""Local byte fixtures only. No API key, network, game process or player files."""
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'game/python-packages'))
import rw_stream


def event(kind,name_only=False,**fields):
    if not name_only:
        fields['type']=kind
    body=json.dumps(fields,ensure_ascii=False)
    return ('event: '+kind+'\r\ndata: '+body+'\r\n\r\n').encode()


def texts(data):
    return [c['text'] for item in data.get('output',[]) for c in item.get('content',[])
            if c.get('type')=='output_text']


DELTA='response.output_text.delta'
DONE='response.completed'
USAGE={'input_tokens':74,'output_tokens':16,'total_tokens':90,
       'input_tokens_details':{'cached_tokens':14}}
PRIVATE='Authorization: Bearer sk-'+'fake-not-a-real-key'


class StreamTests(unittest.TestCase):
    def setUp(self):
        self.out=[]

    def decode(self,data):
        return rw_stream.read(io.BytesIO(data),self.out.append)

    def test_live_deltas_and_authoritative_response(self):
        final={'id':'resp_1','status':'completed','usage':USAGE,
               'output':[{'type':'reasoning','summary':[]},{'type':'message','role':'assistant',
                         'content':[{'type':'output_text','text':'지우야, 안녕!'}]}]}
        def chunks():
            yield b'\xef\xbb\xbf: connected\r\n\r\n'
            yield event('response.created',response={'status':'in_progress'})
            yield event('response.reasoning_summary_text.delta',delta='ignored')
            yield event(DELTA,output_index=1,delta='지우야, ')
            self.assertEqual(self.out,['지우야, '])
            yield event(DELTA,output_index=1,delta='안녕!')
            yield event('response.output_text.done',output_index=1,text='지우야, 안녕!')
            yield event(DONE,response=final)
            self.fail('Reader consumed input after the terminal event')
        result=rw_stream.read(chunks(),self.out.append)
        self.assertEqual(result,final)
        self.assertEqual(self.out,['지우야, ','안녕!'])

    def test_split_utf8_and_sse_fields(self):
        wire=(b': heartbeat\nid: 14\nretry: 2000\n'
              b'event: response.output_text.delta\ndata: {\ndata: "delta": '
              +'"한글 🌸"}\n\n'.encode()
              +event(DELTA,name_only=True,delta='\n둘째 줄')
              +event(DONE,response={'usage':USAGE}).rstrip())
        for width in (1,2,3,7,16,63):
            self.out.clear()
            result=rw_stream.read((wire[i:i+width] for i in range(0,len(wire),width)),self.out.append)
            self.assertEqual(self.out,['한글 🌸','\n둘째 줄'])
            self.assertEqual(result['usage'],USAGE)
            self.assertEqual(texts(result),['한글 🌸\n둘째 줄'])

    def test_ordered_parts_and_done_fallback(self):
        wire=(event(DELTA,output_index=2,content_index=0,delta='끝')+
              event(DELTA,output_index=0,content_index=1,delta='둘')+
              event(DELTA,output_index=0,content_index=0,delta='하')+
              event('response.output_text.done',output_index=0,content_index=0,text='하나')+
              event(DONE,response={'status':'completed','usage':USAGE,'output':[]}))
        result=self.decode(wire)
        self.assertEqual(self.out,['끝','둘','하'])
        self.assertEqual(texts(result),['하나','둘','끝'])
        self.assertEqual(len(result['output']),2)
        self.assertEqual(texts(self.decode(event(DELTA,delta='한 줄')+b'data: [DONE]\n\n')),['한 줄'])

    def test_declared_partial_and_abrupt_disconnect(self):
        partial=event(DELTA,delta='친구: 잠시만')
        stopped=event('response.incomplete',response={
            'usage':USAGE,'incomplete_details':{'reason':'max_output_tokens'}})
        result=self.decode(partial+stopped)
        self.assertEqual(result['status'],'incomplete')
        self.assertEqual(result['usage'],USAGE)
        self.assertEqual(texts(result),['친구: 잠시만'])
        self.assertEqual(self.decode(partial)['error']['code'],'stream_interrupted')
        self.assertEqual(self.decode(b'')['error']['code'],'stream_interrupted')
        blocked=event('response.incomplete',response={'incomplete_details':{'reason':'content_filter'}})
        self.assertEqual(self.decode(partial+blocked)['error']['code'],'content_filter')

    def test_failed_response_never_echoes_request_details(self):
        for wire,code in (
            (event('error',code='insufficient_quota',message=PRIVATE),'insufficient_quota'),
            (event('response.failed',response={'error':{'code':'model_not_found','message':PRIVATE}}),'model_not_found'),
            (event('error',code=PRIVATE,message=PRIVATE),'stream_failed'),
            (event('response.error',error={'type':'rate_limit_error','message':PRIVATE}),'rate_limit_error'),
            (event(DONE,response={'error':{'message':PRIVATE}}),'stream_failed'),
            (event(DONE,response=PRIVATE),'stream_invalid'),
            (event(DELTA,delta={'headers':PRIVATE}),'stream_invalid'),
            (b'data: '+PRIVATE.encode()+b'\n\n','stream_invalid'),
            (b'data: \xff\n\n','stream_invalid')):
            result=self.decode(wire)
            self.assertEqual(result['error']['code'],code)
            self.assertNotIn(PRIVATE,repr(result))
            self.assertFalse(self.out)
        def broken():
            yield b': ping\n\n'
            raise TimeoutError(PRIVATE)
        result=rw_stream.read(broken(),self.out.append)
        self.assertEqual(result,{'status':'failed','error':{'code':'stream_interrupted'}})

    def test_cancel_interrupts_immediately(self):
        def cancel(text):
            self.assertEqual(text,'멈춰')
            raise InterruptedError()
        def wire():
            yield event(DELTA,delta='멈춰')
            self.fail('Cancellation must halt further network reads')
        with self.assertRaises(InterruptedError):
            rw_stream.read(wire(),cancel)


if __name__=='__main__':
    unittest.main()
