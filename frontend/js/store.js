import { mountChat } from './chat.js';

const $ = id => document.getElementById(id);
const page = document.body.dataset.page;
const title = document.body.dataset.title;
const main = $('main');
const money = n => new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n);
const link = p => '/product.html?id='+encodeURIComponent(p.id);
const read = (key, fallback) => {
  try { return JSON.parse(localStorage.getItem('ss-'+key)) ?? fallback; } catch { return fallback; }
};
const write = (key,value) => localStorage.setItem('ss-'+key,JSON.stringify(value));
let cart = read('cart',[]), wishlist = read('wishlist',[]);
const nav = [['women','Women'],['men','Men'],['kids','Kids'],['new','New Arrivals'],['best','Best Sellers']];
const navLinks = nav.map(([id,name])=>`<a href="/${id}.html" ${page===id?'aria-current="page"':''}>${name}</a>`).join('');
$('header').innerHTML = `<div class="announcement">India-wide delivery · Free shipping from ₹1,499</div>
<div class="nav"><a class="logo" href="/">STYLE<span>SENSE</span></a><button id="menu" aria-expanded="false" aria-controls="links">Menu</button><nav id="links">${navLinks}<details class="more-menu"><summary>More categories</summary><div class="more-links"><a href="/new.html?all=1">All clothing</a>${[["Blazer","Tailoring"],["Saree","Sarees"],["Jumpsuit","Jumpsuits"],["Skirt","Skirts"],["Nehru Jacket","Nehru jackets"],["Dungarees","Dungarees"],["Raincoat","Rainwear"],["Sleepwear","Sleepwear"],["Swimwear","Swimwear"]].map(([type,label])=>`<a href="/new.html?all=1&type=${encodeURIComponent(type)}#filters">${label}</a>`).join("")}</div></details></nav>
<div class="actions"><a href="/new.html?all=1#filters">Search</a><a href="/wishlist.html">Wishlist <span id="wish-count"></span></a><a href="/cart.html">Bag <span id="cart-count"></span></a></div></div>`;
$('menu').onclick = () => { const open=$('links').classList.toggle('open'); $('menu').setAttribute('aria-expanded',open); };
$('footer').innerHTML = `<div><a class="logo" href="/">STYLE<span>SENSE</span></a><p>Wear Your Personality.</p></div><div><strong>Shop</strong>${navLinks}</div><div><strong>Help</strong><a href="/contact.html">Contact</a><a href="/faq.html">FAQs</a><a href="/shipping.html">Shipping</a><a href="/returns.html">Returns & refunds</a></div><div><strong>StyleSense</strong><a href="/about.html">About us</a><a href="/privacy.html">Privacy</a><small>Fictional internship storefront</small></div>`;
function counts() {
  $('wish-count').textContent = wishlist.length || '';
  $('cart-count').textContent = cart.reduce((n,line)=>n+line.qty,0) || '';
}
counts();
mountChat($('assistant'),money,link);

function card(p) {
  return `<article class="card"><a href="${link(p)}"><img src="${p.image}" alt="${p.name} editorial reference" loading="lazy"></a>
  <button class="heart" aria-pressed="${wishlist.includes(p.id)}" aria-label="Toggle wishlist for ${p.name}" data-wish="${p.id}">${wishlist.includes(p.id)?'♥':'♡'}</button>
  <p class="eyebrow">${p.category} / ${p.type}</p><a class="product-name" href="${link(p)}">${p.name}</a>
  <p class="price">${money(p.price)} <del>${money(p.original_price)}</del>${p.stock?'':' · Sold out'}</p></article>`;
}
const grid = products => products.length ? `<div class="grid">${products.map(card).join('')}</div>` : '<p>No products found.</p>';
const heading = (subtitle,name) => `<div class="page-title"><p class="eyebrow">${subtitle}</p><h1>${name}</h1></div>`;

async function start() {
  const response=await fetch('/api/store');
  if (!response.ok) throw Error('Store unavailable');
  const {business, products, faqs}=await response.json();
  const byId=Object.fromEntries(products.map(p=>[p.id,p]));
  const query=new URLSearchParams(location.search);
  const shipping=business.shipping;
  function home() {
    main.innerHTML = `<section class="hero"><div class="hero-content"><p class="eyebrow">THE EVERYDAY EDIT</p><h1>Wear Your<br>Personality.</h1><p>Everyday staples, considered layers, and clothes for the way you live.</p><a class="button light" href="/new.html">Explore new arrivals <span>↗</span></a></div></section>
    <div class="benefits"><a href="/shipping.html">India-wide delivery</a><a href="/returns.html">14-day returns</a><button id="shop-sia">Get help from SIA</button></div>
    <section class="wrap"><div class="section-line"><div><p class="eyebrow">FIND YOUR FIT</p><h2>Shop by collection</h2></div><a href="/new.html?all=1">View all clothing ↗</a></div>
    <div class="collections">${[['Women',6],['Men',1],['Kids',9]].map(([name,img])=>`<a href="/${name.toLowerCase()}.html"><img src="/assets/images/${img}.jpg" alt=""><span>${name} <b>↗</b></span></a>`).join('')}</div></section>
    <section class="wrap"><p class="eyebrow">JUST IN</p><h2>New arrivals</h2>${grid(products.filter(p=>p.new_arrival).slice(-8).reverse().slice(0,4))}</section>`;
    $('shop-sia').onclick=()=>document.getElementById('chat-launch').click();
  }
  function catalogue() {
    const all=page==='new' && query.has('all');
    const base=products.filter(p=>all || (page==='new'?p.new_arrival:page==='best'?p.best_seller:p.category===title));
    const collection=['men','women','kids'].includes(page);
    if(!all && page==='new') base.reverse();
    if(collection) base.sort((a,b)=>Number(b.new_arrival)-Number(a.new_arrival));
    const types=[...new Set(base.map(p=>p.type))].sort();
    const sizes=[...new Set(base.flatMap(p=>p.sizes))];
    const options=xs=>xs.map(x=>`<option>${x}</option>`).join('');
    const edits={
      men:{copy:'Relaxed layers, clean tailoring and modern Indian occasionwear.',images:[1,2,3],types:['Shirt','Jeans','Blazer','Kurta','Joggers']},
      women:{copy:'Fluid silhouettes, everyday separates and pieces for special occasions.',images:[7,8,9],types:['Dress','Jeans','Saree','Jumpsuit','Skirt']},
      kids:{copy:'Colourful playwear, comfortable layers and outfits for celebrations.',images:[13,14,17],types:['T-shirt','Dress','Dungarees','Raincoat','Lehenga']},
    };
    const edit=edits[page];
    const intro=edit?`<section class="collection-hero collection-${page}"><div class="collection-copy">
      <p class="eyebrow">The StyleSense collection</p><h1>${title}</h1><p>${edit.copy}</p>
      <a class="collection-jump" href="#filters">Browse ${base.length} styles ↓</a></div>
      <div class="collection-photos" aria-hidden="true">${edit.images.map(img=>`<img src="/assets/images/edits/${img}.jpg" alt="">`).join('')}</div></section>`:heading('THE STYLESENSE COLLECTION',all?'All clothing':title);
    const shortcuts=edit?`<div class="garment-shortcuts" role="group" aria-label="Shop by garment">
      ${[['','All styles'],...edit.types.map(type=>[type,type])].map(([value,label])=>`<button type="button" data-garment="${value}" aria-pressed="false">${label}</button>`).join('')}
      <a href="#type">More styles ↓</a></div>`:'';
    main.innerHTML=intro+`<section class="wrap catalogue">${shortcuts}<form id="filters" class="filters">
    <label>Search<input id="search" type="search" placeholder="Jeans, linen, black…"></label>
    <label>Category<select id="category"><option value="">All categories</option>${options([...new Set(base.map(p=>p.category))])}</select></label>
    <label>Garment<select id="type"><option value="">All garments</option>${options(types)}</select></label>
    <label>Size<select id="size"><option value="">All sizes</option>${options(sizes)}</select></label>
    <label>Max price (₹)<input id="budget" type="number" min="0" placeholder="Any price"></label>
    <label>Sort<select id="sort"><option value="">Featured</option><option value="low">Price ↑</option><option value="high">Price ↓</option><option value="name">Name A–Z</option></select></label></form>
    <p id="result-count" aria-live="polite"></p><div id="results"></div></section>`;
    function filter() {
      const q=$('search').value.trim().toLowerCase();
      const rows=base.filter(p=>[p.name,p.description,p.colours.join(' '),p.material].join(' ').toLowerCase().includes(q)
        && (!$('category').value||p.category===$('category').value) && (!$('type').value||p.type===$('type').value)
        && (!$('size').value||p.sizes.includes($('size').value)) && (!$('budget').value||p.price<=Number($('budget').value)));
      const sort=$('sort').value;
      if(sort) rows.sort((a,b)=>sort==='name'?a.name.localeCompare(b.name):sort==='low'?a.price-b.price:b.price-a.price);
      $('result-count').textContent=`${rows.length} product${rows.length===1?'':'s'}`;
      $('results').innerHTML=grid(rows);
      for(const chip of main.querySelectorAll('[data-garment]')) chip.setAttribute('aria-pressed',chip.dataset.garment===$('type').value);
    }
    if(types.includes(query.get('type'))) $('type').value=query.get('type');
    for(const chip of main.querySelectorAll('[data-garment]')) chip.onclick=()=>{
      $('type').value=chip.dataset.garment;
      filter();
    };
    $('filters').oninput=filter;
    $('filters').onsubmit=e=>e.preventDefault();
    filter();
  }
  function product() {
    const p=byId[query.get('id')];
    if(!p){main.innerHTML=heading('PRODUCT DETAILS','Product unavailable')+'<div class="wrap"><a href="/new.html?all=1">Browse all clothing ↗</a></div>';return;}
    main.innerHTML=`<section class="wrap detail"><img src="${p.image}" alt="${p.name} editorial reference"><div>
      <p class="eyebrow">${p.category} / ${p.id}</p><h1>${p.name}</h1><p class="price">${money(p.price)} <del>${money(p.original_price)}</del></p>
      <p>${p.description}</p><p><strong>Material</strong> · ${p.material}</p><p id="stock">${p.stock?p.stock+' available':'Sold out'}</p>
      <form id="add"><label>Size<select id="variant-size" required><option value="">Choose size</option>${p.sizes.map(s=>`<option>${s}</option>`).join('')}</select></label>
      <div class="purchase-actions"><button class="button secondary" ${p.stock?'':'disabled'}>Add to bag</button>
      <button class="button" id="buy-now" value="buy" ${p.stock?'':'disabled'}>Buy now</button></div></form>
      <p id="bag-status" role="status"></p><button data-wish="${p.id}" aria-pressed="${wishlist.includes(p.id)}">Wishlist</button> <a href="/faq.html#sizes">Size guide ↗</a>
      <p><a href="/shipping.html">Delivery</a> · <a href="/returns.html">Returns</a></p></div></section>`;
    $('add').onsubmit=e=>{
      e.preventDefault();
      const size=$('variant-size').value;
      if(e.submitter?.value==='buy'){
        location.href='/cart.html?'+new URLSearchParams({buy:p.id,size});
        return;
      }
      if(cart.filter(x=>x.id===p.id).reduce((n,x)=>n+x.qty,0)>=p.stock){$('bag-status').textContent='You have reached the available stock.';return;}
      const existing=cart.find(x=>x.id===p.id&&x.size===size);
      if(existing) existing.qty++; else cart.push({id:p.id,size,qty:1});
      write('cart',cart);counts();$('bag-status').textContent='Added to your bag.';
    };
  }
  function buyNow() {
    const p=byId[query.get('buy')];
    const size=query.get('size');
    const available=p?.stock && p.sizes.includes(size);
    main.innerHTML=heading('DEMO CHECKOUT','Buy now')+`<div class="wrap bag">${available?`
      <article class="line"><img src="${p.image}" alt=""><div><a href="${link(p)}">${p.name}</a><p>Size ${size} · Quantity 1</p></div></article>
      <section class="total"><h2>Summary</h2><p>Subtotal <b>${money(p.price)}</b></p>
      <p>Delivery <b>${money(deliveryCharge(p.price))}</b></p>
      <p>Total <b>${money(p.price+deliveryCharge(p.price))}</b></p>
      <button id="checkout" class="button">Place demo order</button><small>No payment collected</small>
      <p id="checkout-note" role="status"></p></section>`:'<p>This item or size is unavailable.</p>'}</div>`;
    if(available) $('checkout').onclick=()=>{
      $('checkout').disabled=true;
      $('checkout-note').textContent='Demo order complete. No payment was collected.';
    };
  }
  const deliveryCharge=subtotal=>subtotal && subtotal<shipping.free_from?shipping.charge:0;
  function bag() {
    const subtotal=cart.reduce((n,x)=>n+byId[x.id].price*x.qty,0);
    const delivery=deliveryCharge(subtotal);
    main.innerHTML=heading('YOUR SELECTION','Shopping bag')+`<div class="wrap bag">${cart.length?`<div>${cart.map((x,i)=>{
      const p=byId[x.id];return `<article class="line"><img src="${p.image}" alt=""><div><a href="${link(p)}">${p.name}</a><p>${x.size} · ${money(p.price)}</p>
      <button data-qty="${i}" data-delta="-1" aria-label="Decrease quantity">−</button> <span>${x.qty}</span> <button data-qty="${i}" data-delta="1" aria-label="Increase quantity">+</button> <button data-remove="${i}">Remove</button></div></article>`;}).join('')}</div>
      <section class="total"><h2>Summary</h2><p>Subtotal <b>${money(subtotal)}</b></p><p>Delivery <b>${money(delivery)}</b></p><p>Total <b>${money(subtotal+delivery)}</b></p><button id="checkout" class="button">Simulate checkout</button><small>Demo checkout · No payment collected</small></section>`:'<div><p>Your bag is empty.</p><a href="/new.html">Shop new arrivals ↗</a></div>'}</div><p class="wrap" id="checkout-note" role="status"></p>`;
    if($('checkout')) $('checkout').onclick=()=>{cart=[];write('cart',cart);counts();bag();$('checkout-note').textContent='Demo order complete. No payment was collected.';};
  }
  function saved(){main.innerHTML=heading('YOUR FAVOURITES','Wishlist')+`<div class="wrap">${grid(wishlist.map(id=>byId[id]).filter(Boolean))}</div>`;}
  function info(){
    const keys={faq:Object.keys(faqs),shipping:['shipping'],returns:['returns','refund','exchange','cancellation'],privacy:['privacy'],contact:['support']}[page];
    main.innerHTML=heading('STYLESENSE',title)+`<section class="wrap prose">${keys?keys.map(key=>`<details id="${key}" ${page!=='faq'||location.hash==='#'+key?'open':''}><summary>${faqs[key][0]}</summary><p>${faqs[key][1]}</p></details>`).join(''):`<h2>${business.company.tagline}</h2><p>${business.company.about}</p><a href="/new.html?all=1">Explore clothing ↗</a>`}</section>`;
  }
  // Old bag entries can contain colour variants. Combine them by product and size.
  const merged=new Map();
  for(const {id,size,qty} of cart){
    const p=byId[id];
    if(!p?.sizes?.includes(size) || !Number.isInteger(qty) || qty<=0) continue;
    const key=id+':'+size;
    const current=merged.get(key);
    merged.set(key,{id,size,qty:(current?.qty??0)+qty});
  }
  cart=[...merged.values()];
  counts();
  if(page==='index') home(); else if(nav.some(([id])=>id===page)) catalogue(); else if(page==='product') product(); else if(page==='cart') query.has('buy')?buyNow():bag(); else if(page==='wishlist') saved(); else info();
  main.addEventListener('click',e=>{
    const target=e.target.closest('button');
    if(!target)return;
    const {wish,qty,delta,remove}=target.dataset;
    if(wish){
      wishlist=wishlist.includes(wish)?wishlist.filter(id=>id!==wish):[...wishlist,wish];
      write('wishlist',wishlist); counts();
      if(page==='wishlist') saved(); else {target.setAttribute('aria-pressed',wishlist.includes(wish));if(target.classList.contains('heart'))target.textContent=wishlist.includes(wish)?'♥':'♡';}
    }
    if(remove!==undefined||qty!==undefined){
      if(remove!==undefined)cart.splice(Number(remove),1);
      else {const x=cart[Number(qty)], stock=byId[x.id].stock;
        if(Number(delta)<0||cart.filter(y=>y.id===x.id).reduce((n,y)=>n+y.qty,0)<stock)x.qty+=Number(delta);
        cart=cart.filter(y=>y.qty>0);}
      write('cart',cart);counts();bag();
    }
  });
}
start().catch(()=>{main.textContent='The store is temporarily unavailable. Please reload.';});
