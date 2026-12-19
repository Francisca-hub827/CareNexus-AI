/* A held recognition reference, live feedback and a user-approved recording fallback. */
let cnRecognition=null,cnPublicRecorder=null,cnPublicStream=null,cnPublicAudioUrl=null,cnPublicTimer=null;
function cnVoiceStop(){if(cnRecognition){try{cnRecognition.abort()}catch{}cnRecognition=null;}}
function cnDictate(inputId,statusId){
 const input=document.getElementById(inputId), status=document.getElementById(statusId);
 const say=t=>{if(status&&status.isConnected)status.textContent=t;else if(typeof toast==='function')toast(t);};
 if(!input)return;
 const R=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!R){say('Browser dictation is unavailable. Try Voice message, or Windows key + H.');return;}
 if(cnRecognition){cnVoiceStop();say('Dictation stopped.');return;}
 if(!confirm('Use the microphone? Browser speech recognition may process audio online. Do not speak personal or patient information.'))return;
 const r=new R();cnRecognition=r;r.lang='en-GB';r.interimResults=true;r.continuous=false;
 let prefix=input.value.trim(),heard=false,failed=false;
 r.onstart=()=>say('Listening… speak clearly.');
 r.onresult=ev=>{if(!input.isConnected){cnVoiceStop();return}heard=true;let transcript=Array.from(ev.results).map(x=>x[0].transcript).join(' ');input.value=(prefix?prefix+' ':'')+transcript;input.focus();say('Review your transcript before sending.');};
 r.onerror=ev=>{failed=true;const messages={'not-allowed':'Microphone access denied. Allow it in your browser site settings.','audio-capture':'No working microphone was found.','no-speech':'No speech detected. Try again or use Voice message.','network':'Browser speech service could not connect. Try Voice message.'};say(messages[ev.error]||'Dictation unavailable ('+ev.error+'). Try Voice message or Windows key + H.');};
 r.onend=()=>{if(cnRecognition===r)cnRecognition=null;if(!heard&&!failed)say('No speech received. Try Voice message.');};
 try{say('Starting microphone…');r.start()}catch(err){cnRecognition=null;say('Could not start dictation. Try Voice message.')}
}
function cnPublicCleanup(){clearTimeout(cnPublicTimer);if(cnPublicRecorder&&cnPublicRecorder.state!=='inactive'){cnPublicRecorder.onstop=null;cnPublicRecorder.stop()}cnPublicStream?.getTracks().forEach(t=>t.stop());cnPublicStream=null;cnPublicRecorder=null;if(cnPublicAudioUrl)URL.revokeObjectURL(cnPublicAudioUrl);cnPublicAudioUrl=null;const p=document.getElementById('publicVoicePanel');if(p){p.hidden=true;p.innerHTML=''}}
async function cnPublicRecord(){
 if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){document.getElementById('publicVoiceStatus').textContent='Recording needs a supported browser and localhost or HTTPS. Use Windows key + H or type.';return}
 if(!confirm('Record a general question? If you choose Transcribe, the recording will be sent to the configured speech service. Do not record personal or medical details.'))return;
 cnVoiceStop();cnPublicCleanup();const p=document.getElementById('publicVoicePanel');if(!p)return;
 try{cnPublicStream=await navigator.mediaDevices.getUserMedia({audio:true});if(!p.isConnected){cnPublicCleanup();return}let parts=[];const r=new MediaRecorder(cnPublicStream);cnPublicRecorder=r;r.ondataavailable=e=>{if(e.data.size)parts.push(e.data)};
 r.onstop=()=>{clearTimeout(cnPublicTimer);cnPublicStream?.getTracks().forEach(t=>t.stop());cnPublicStream=null;if(!p.isConnected||!parts.length){cnPublicCleanup();return}const blob=new Blob(parts,{type:r.mimeType||parts[0].type});cnPublicAudioUrl=URL.createObjectURL(blob);p.innerHTML='<audio controls></audio><div class="row"><button type="button" id="cnTranscribe">Transcribe</button><button type="button" class="secondary" onclick="cnPublicCleanup()">Discard</button></div><small>Review the transcript before sending.</small>';p.querySelector('audio').src=cnPublicAudioUrl;p.querySelector('#cnTranscribe').onclick=async e=>{e.target.disabled=true;let status=document.getElementById('publicVoiceStatus');status.textContent='Transcribing…';try{let f=new FormData();f.append('file',blob,'voice');let res=await fetch('/api/v2/public/transcribe',{method:'POST',body:f});let data=await res.json();if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:'Transcription failed');if(document.getElementById('publicQuestion')){document.getElementById('publicQuestion').value=data.text;status.textContent='Transcript ready. Review before sending.';}cnPublicCleanup()}catch(err){status.textContent=err.message;e.target.disabled=false}}};
 r.start();p.hidden=false;p.innerHTML='<div class="row"><b>● Recording… maximum 30 seconds</b><button type="button" id="cnStopRecording">Stop & preview</button><button type="button" class="secondary" onclick="cnPublicCleanup()">Cancel</button></div>';p.querySelector('#cnStopRecording').onclick=()=>{if(r.state!=='inactive')r.stop()};cnPublicTimer=setTimeout(()=>{if(r.state!=='inactive')r.stop()},30000);
 }catch(err){cnPublicCleanup();const s=document.getElementById('publicVoiceStatus');if(s)s.textContent='Microphone permission denied or device unavailable. Check site settings.'}
}
window.addEventListener('pagehide',()=>{cnVoiceStop();cnPublicCleanup()});
