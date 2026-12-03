import json,sys,time,os,urllib.request
key=json.load(open(os.path.expanduser('~/.config/assemblyai/config.json')))['api_key']
H={'authorization':key}
def req(url,data=None,ct='application/json'):
    r=urllib.request.Request(url,data=data,headers={**H,'content-type':ct})
    return json.load(urllib.request.urlopen(r,timeout=600))
src,out=sys.argv[1],sys.argv[2]
up=req('https://api.assemblyai.com/v2/upload',open(src,'rb').read(),'application/octet-stream')['upload_url']
t=req('https://api.assemblyai.com/v2/transcript',json.dumps({'audio_url':up,'speech_models':['universal-3-pro','universal-2'],'language_code':'en','punctuate':True,'format_text':True,'disfluencies':True,'keyterms_prompt':['software factory','software factories','Claude Code','Codex','Anthropic','OpenAI','agents','agents.md','Cursor','Devin','Factory','StrongDM','verification loops','cloud agents','GitHub','pull request','Opus','Sonnet','GPT']}).encode())
tid=t['id']
while True:
    time.sleep(5)
    t=req('https://api.assemblyai.com/v2/transcript/'+tid)
    if t['status'] in('completed','error'):break
if t['status']=='error':
    print('ERR',t.get('error'));sys.exit(1)
json.dump(t,open(out,'w'))
print('ok',len(t['words']),'words')
