from pathlib import Path
import shutil, sys

src = Path("bawes-social-accueil-v3.html")
dst = Path("bawes-social-accueil-v4.html")

if not src.exists():
    sys.exit("ERREUR : fichier V3 introuvable.")

html = src.read_text(encoding="utf-8")

if "BAWES_SOCIAL_V4_CLEAN" in html:
    sys.exit("La V4 est déjà présente.")

css = r"""
/* BAWES_SOCIAL_V4_CLEAN */
:root{--b4-blue:#1877f2;--b4-navy:#172747;--b4-gold:#e7a928;--b4-bg:#f0f2f5}
body{background:var(--b4-bg)!important;color:#1c1e21}
#bawesV3Header{
 position:sticky;top:0;z-index:99999;
 min-height:62px;padding:7px 18px;
 display:flex;align-items:center;gap:15px;
 background:#fff;border-bottom:1px solid #ddd;
 box-shadow:0 1px 4px #00000012
}
.b3-brand{min-width:190px}
.b3-brand img{width:43px;height:43px;border:2px solid var(--b4-gold)}
.b3-brand strong{color:var(--b4-navy);font-size:18px}
.b3-search{background:#f0f2f5;border-radius:25px;padding:12px 17px}
.b3-header-actions{display:flex;align-items:center;gap:8px}
.b3-header-actions a,.b3-header-actions button{
 display:inline-flex;align-items:center;justify-content:center;
 min-height:40px;min-width:40px;border:0;border-radius:22px;
 background:#f0f2f5;color:var(--b4-navy);text-decoration:none;
 padding:8px 12px;font-weight:650
}
#bawesV3Stories{display:none!important}
#bawesV3Left,#bawesV3Right{display:none!important}
#homeV1{max-width:1180px;margin:0 auto;padding:18px 14px}
#homeV1>*{box-sizing:border-box}
#feed{max-width:720px;margin:18px auto!important}
#feed>*,#feed article{
 background:#fff;border:1px solid #e0e2e6;
 border-radius:12px!important;box-shadow:0 1px 3px #0000000d;
 margin-bottom:12px
}
#membersPanel{
 background:#fff;border-radius:12px;padding:14px;
 border:1px solid #e0e2e6;margin:14px auto;max-width:720px
}
#socialBottomNav{
 position:fixed;bottom:0;left:0;right:0;z-index:99998;
 background:#fff!important;border-top:1px solid #ddd;
 box-shadow:0 -2px 10px #00000012!important
}
#socialBottomNav button{font-weight:650}
body{padding-bottom:75px}
button{cursor:pointer}
input,textarea,select{
 border-radius:9px!important;max-width:100%
}
@media(min-width:1051px){
 #homeV1{display:block}
 #feed{width:min(100%,720px)}
}
@media(max-width:700px){
 #bawesV3Header{min-height:56px;padding:6px 9px;gap:7px}
 .b3-brand{min-width:0;gap:5px}
 .b3-brand img{width:36px;height:36px}
 .b3-brand strong{font-size:13px}
 .b3-search{font-size:0;flex:0 0 36px;padding:10px}
 .b3-search:before{content:"⌕";font-size:21px}
 .b3-header-actions{gap:4px}
 .b3-header-actions a,.b3-header-actions button{
  min-width:33px;min-height:34px;padding:5px;font-size:12px
 }
 #homeV1{padding:9px 7px}
 #feed{width:100%;margin:10px auto!important}
 #membersPanel{margin:10px 0;padding:11px}
}
"""

if "</style>" not in html:
    sys.exit("ERREUR : bloc CSS introuvable.")

html = html.replace("</style>", css + "\n</style>", 1)

js = r"""
<script>
/* BAWES SOCIAL V4 : nettoyage de l'ancien en-tête */
(function(){
 function cleanBawesHeader(){
   const top=document.getElementById("bawesV3Header");
   if(!top)return;
   const actions=top.querySelector(".b3-header-actions");
   if(!actions)return;

   document.querySelectorAll(".logo").forEach(el=>{
     if(!top.contains(el) && el.querySelector('img[alt*="BAWES"]')){
       el.style.display="none";
     }
   });

   const oldLogout=document.getElementById("logoutButton");
   if(oldLogout && !top.contains(oldLogout)){
     actions.appendChild(oldLogout);
     oldLogout.style.display="";
     oldLogout.style.marginLeft="4px";
   }

   document.querySelectorAll('a[href="bawes-world.html"]').forEach(link=>{
     if(!top.contains(link)){
       link.textContent="BAWES WORLD";
       link.style.fontSize="12px";
       actions.appendChild(link);
     }
   });

   document.querySelectorAll(".nav").forEach(nav=>{
     if(!top.contains(nav))nav.style.display="none";
   });

   const fakeStories=document.getElementById("bawesV3Stories");
   if(fakeStories)fakeStories.remove();

   document.querySelectorAll("body *").forEach(el=>{
     if(el.children.length===0 &&
        el.textContent.trim()==="Le Tableau sera activé dans une prochaine étape."){
       el.textContent="";
     }
   });
 }
 if(document.readyState==="loading"){
   document.addEventListener("DOMContentLoaded",cleanBawesHeader);
 }else{cleanBawesHeader();}
})();
</script>
"""

if "</body>" in html:
    html = html.replace("</body>", js + "\n</body>", 1)
else:
    html += js

checks = {
 "Nouvelle présentation V4": "BAWES_SOCIAL_V4_CLEAN" in html,
 "Logo intégré": "data:image/png;base64," in html,
 "Inscription conservée": "socialSignupForm" in html,
 "Connexion conservée": "socialLoginForm" in html,
 "Fil d'actualité conservé": 'id="feed"' in html,
 "Profil conservé": 'id="membersPanel"' in html,
 "Navigation conservée": 'id="socialBottomNav"' in html,
 "Nettoyage de l'en-tête": "cleanBawesHeader" in html
}

print("=== VERIFICATIONS V4 ===")
for name, ok in checks.items():
    print(("OK" if ok else "ECHEC"), "-", name)

if not all(checks.values()):
    sys.exit("V4 non créée : contrôle incomplet.")

shutil.copy2(src, Path("bawes-social-accueil-v3.sauvegarde.html"))
dst.write_text(html, encoding="utf-8")

print("\nSUCCES :", dst)
print("Taille :", dst.stat().st_size, "octets")
print("Sauvegarde V3 créée.")
