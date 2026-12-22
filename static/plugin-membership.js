"use strict";
const $=id=>document.getElementById(id);
const reasons={professional_verification_required:"변호사 자격 승인 후 이용할 수 있습니다.",no_active_entitlement:"현재 유효한 이용권이 확인되지 않습니다.",active:"현재 계정에 이용권이 확인되었습니다."};
async function refresh(){
  $("refresh").disabled=true;
  $("status").textContent="확인 중";$("admin").hidden=true;$("expiry").hidden=true;$("account-id").hidden=true;
  try{
    const r=await fetch("/api/plugin/access",{credentials:"same-origin",cache:"no-store"});
    if(r.status===401){$("status").textContent="로그인 필요";$("detail").textContent="LAWYGO 계정으로 로그인하세요.";$("login").hidden=false;return}
    if(!r.ok)throw new Error("서버 응답을 확인할 수 없습니다.");
    const a=await r.json();$("login").hidden=true;
    $("status").textContent=a.active?"이용 가능":"권한 확인 필요";
    $("detail").textContent=reasons[a.reason]||"계정 상태를 확인하세요.";
    if(a.expires_at){$("expiry").hidden=false;$("expiry").textContent="유효기간: "+new Date(a.expires_at*1000).toLocaleString("ko-KR",{timeZone:"Asia/Seoul"})}
    $("account-id").hidden=false;$("account-id").textContent="계정 ID: "+a.account_id;
    $("connection").textContent=a.mcp_enabled?"연결 서버 사용 가능 · ChatGPT 플러그인 등록은 별도 확인 필요":"ChatGPT 연결은 검증 중입니다.";
    $("admin").hidden=!a.is_admin;
  }catch(e){$("status").textContent="확인 실패";$("detail").textContent=e.message;$("login").hidden=false}
  finally{$("refresh").disabled=false}
}
async function grant(revoke){
  const user_id=$("target").value.trim(),days=Number($("days").value);
  if(!user_id||!Number.isInteger(days)||days<1||days>90){$("admin-result").textContent="계정 ID와 1~90일을 입력하세요.";return}
  if(!confirm(revoke?"대상 회원의 파일럿 이용권을 회수하시겠습니까?":"대상 회원에게 기간 제한 파일럿 이용권을 부여하시겠습니까?"))return;
  const csrf=document.cookie.split("; ").find(x=>x.startsWith("lawygo_cms_csrf="))?.split("=")[1]||"";
  $("issue").disabled=$("revoke").disabled=true;
  try{
    const r=await fetch("/api/plugin/pilot",{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRF-Token":decodeURIComponent(csrf)},body:JSON.stringify({user_id,days,revoke})});
    const d=await r.json();
    if(!r.ok)throw new Error(typeof d.detail==="string"?d.detail:"처리할 수 없습니다.");
    $("admin-result").textContent=revoke?"파일럿 회수 완료. 기존 구독 권한은 별도로 유지됩니다.":"파일럿 이용권 발급 완료.";
  }catch(e){$("admin-result").textContent=e.message}
  finally{$("issue").disabled=$("revoke").disabled=false}
}
$("refresh").addEventListener("click",refresh);$("issue").addEventListener("click",()=>grant(false));$("revoke").addEventListener("click",()=>grant(true));refresh();
