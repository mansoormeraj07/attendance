/* Glass theme: builds the floating sidebar on the admin page from its sections. */
/* edge toggle + tooltips for the floating sidebar (dashboard rail or admin nav) */
function sidebar(nav){
 if(!nav||document.getElementById('gtoggle'))return;
 [].forEach.call(nav.querySelectorAll('a,.rbtn'),function(a){var l=a.querySelector('.rl,span');var t=l?l.textContent.trim():(a.getAttribute('title')||'');if(t)a.setAttribute('data-tip',t)});
 var b=document.createElement('button');b.id='gtoggle';b.type='button';b.setAttribute('aria-label','Expand or collapse the menu');b.innerHTML='<svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg>';
 function set(on){nav.classList.toggle('pin',on);b.classList.toggle('pin',on);try{localStorage.setItem('gl_pin',on?'1':'0')}catch(e){}}
 b.onclick=function(){set(!nav.classList.contains('pin'))};document.body.appendChild(b);
 try{if(localStorage.getItem('gl_pin')==='1')set(true)}catch(e){}
}
(function(){
var cards=[].slice.call(document.querySelectorAll('main .card'));
if(document.getElementById('rail')){sidebar(document.getElementById('rail'));return}
if(!cards.length)return;
var I={over:'<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
sub:'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',brand:'<circle cx="12" cy="12" r="9"/><circle cx="8.5" cy="10" r="1.2"/><circle cx="12" cy="7.5" r="1.2"/><circle cx="15.5" cy="10" r="1.2"/>',
shift:'<path d="M4 19V9M10 19V5M16 19v-7M21 19H3"/>',sync:'<path d="M20 6v5h-5M4 18v-5h5"/><path d="M19 11a7 7 0 00-12-3M5 13a7 7 0 0012 3"/>',
lock:'<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>',users:'<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.6-4 3.2-6 6.5-6s5.9 2 6.5 6M16 5a3.5 3.5 0 010 6.5M18.5 14.5c1.7.8 2.7 2.7 3 5.5"/>',
dot:'<circle cx="12" cy="12" r="3"/>',out:'<path d="M9 4H5v16h4M16 8l4 4-4 4M20 12H9"/>',dash:'<path d="M4 13h6V4H4zM14 20h6V11h-6zM4 20h6v-4H4zM14 7h6V4h-6z"/>'};
function ic(t){t=t.toLowerCase();return /overview/.test(t)?I.over:/subscr|timer|demo/.test(t)?I.sub:/brand|logo/.test(t)?I.brand:/shift|time/.test(t)?I.shift:/sync/.test(t)?I.sync:/two-step|security|password/.test(t)?I.lock:/user|people|access/.test(t)?I.users:I.dot}
var nav=document.createElement('nav');nav.id='gnav';nav.setAttribute('aria-label','Admin sections');
var bt=document.querySelector('.bar .tile');var h='<div class="gb"><i>'+(bt?bt.innerHTML:'A')+'</i><span>Admin</span></div>';
var links=[];
cards.forEach(function(c,i){var hd=c.querySelector('h2');if(!hd)return;var t=hd.textContent.trim();if(!c.id)c.id='sec'+i;c.style.scrollMarginTop='90px';
 h+='<a href="#'+c.id+'" data-t="'+c.id+'"><svg viewBox="0 0 24 24">'+ic(t)+'</svg><span>'+t.replace(/</g,'&lt;')+'</span></a>'});
h+='<div class="gs"></div><a href="index.php"><svg viewBox="0 0 24 24">'+I.dash+'</svg><span>Dashboard</span></a><a href="logout.php"><svg viewBox="0 0 24 24">'+I.out+'</svg><span>Log out</span></a>';
nav.innerHTML=h;document.body.appendChild(nav);document.body.classList.add('has-gnav');sidebar(nav);
var an=[].slice.call(nav.querySelectorAll('a[data-t]'));
function spy(){var y=window.scrollY+140,cur=an[0];an.forEach(function(a){var e=document.getElementById(a.dataset.t);if(e&&e.offsetTop<=y)cur=a});an.forEach(function(a){a.classList.toggle('on',a===cur)})}
window.addEventListener('scroll',spy,{passive:true});spy();
})();
