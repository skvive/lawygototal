"use strict";
const button=document.getElementById("approve");
if(button)button.addEventListener("click",async()=>{
  button.disabled=true;
  const status=document.getElementById("status");
  const csrf=document.cookie.split("; ").find(x=>x.startsWith("lawygo_cms_csrf="))?.split("=")[1]||"";
  try{
    const res=await fetch("/api/plugin/oauth/authorize",{method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json","X-CSRF-Token":decodeURIComponent(csrf)},body:button.dataset.request});
    if(!res.ok)throw new Error("연결 요청을 확인할 수 없습니다.");
    const {redirect}=await res.json();
    const url=new URL(redirect);
    if(url.origin!=="https://chatgpt.com"||url.pathname!=="/connector_platform_oauth_redirect")throw new Error("연결 주소가 올바르지 않습니다.");
    location.assign(url.href);
  }catch(e){status.textContent=e.message;button.disabled=false}
});
