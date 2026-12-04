// MahallaSeyf 2.0 - interfeys mantig'i
const $ = (s) => document.querySelector(s);
const $$ = (s) => [...document.querySelectorAll(s)];
const F = Charts.fmt, N = (v) => F(v, 0), pct = (v, d = 1) => F(v * 100, d) + " %";
const PAGES = [
  ["Ro'yxatni yuklash", "\"Onlayn mahalla\" eksport faylini yuklang — shaxsiy ma'lumotlar avtomatik olib tashlanadi"],
  ["Umumiy ko'rinish", "Mahalla holati: avtomatik xulosalar va asosiy ko'rsatkichlar"],
  ["Ko'chalar", "Qaysi ko'chada qanday muammo — issiqlik xaritasi"],
  ["Tavsiyalar", "Ustuvor oilalar: bandlik, kambag'allikdan chiqarish, daromadni oshirish (qarorni xodim qabul qiladi)"],
  ["Simulyator", "Nima bo'ladi, agar... — dastur ta'sirini oldindan baholash (dastlabki hisob)"],
  ["Ish rejasi", "Har bir oila bo'yicha harakat, mas'ul, muddat va holat"],
  ["Oylik hisobot", "Mahalla raisi va tuman uchun bir sahifalik hisobot — chop eting yoki PDF ga saqlang"],
  ["Maxfiylik", "Qayta identifikatsiya xavfi, sintetik nusxa va ulashiladigan hisobot"],
  ["Sinov rejimi", "Hokim yordamchisi tavsiyalarni baholaydi — aniqlik va vaqt avtomatik hisoblanadi"],
  ["Sozlamalar", "Ustuvorlik qoidalari vaznlari — mahalla bilan kelishib o'zgartiring"],
  ["Yo'riqnoma", "Tizim qanday ishlaydi va maxfiylik qanday ta'minlanadi"],
];
const DIR = { "Bandlikni ta'minlash": ["#0ea5e9", "briefcase"], "Kambag'allikdan chiqarish": ["#ef4444", "users"], "Daromadni oshirish": ["#f59e0b", "chart"] };
const HOLAT = ["yangi", "jarayonda", "bajarildi"];
let P = null, R = null, T = null, PLAN = [], VZ = null, F_ = { dir: "all", kocha: "all", q: "", top: false };

function show(i) {
  $$(".page").forEach((p, k) => p.classList.toggle("on", k == i));
  $$("#menu a").forEach((a) => a.classList.toggle("on", a.dataset.p == i));
  $("#title").textContent = PAGES[i][0]; $("#subtitle").textContent = PAGES[i][1];
  history.replaceState(null, "", "#" + i);
  if (i >= 1 && i <= 7 && i != 5 && !R) { $$(".page")[i].querySelector(".col16").innerHTML = need(); return; }
  ({ 4: sim, 5: plan, 6: report, 8: testPage, 9: settings })[i]?.();
}
function toast(m, ic = "check") { const t = $("#toast"); t.innerHTML = icon(ic, 16) + m; t.classList.add("on"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("on"), 2600); }
const empty = (ic, h, p) => `<div class="card empty"><div class="big">${icon(ic, 32)}</div><h3>${h}</h3><p>${p}</p></div>`;
const need = () => empty("upload", "Avval ro'yxatni yuklang", "\"Ro'yxatni yuklash\" bo'limida faylni tanlang yoki sinov namunasini oching va \"Tahlil qilish\"ni bosing.");
const dirBadge = (y) => `<span class="badge" style="background:${DIR[y][0]}1a;color:${DIR[y][0]}">${icon(DIR[y][1], 12)}${y}</span>`;
const scoreColor = (b) => b >= 70 ? "#ef4444" : b >= 50 ? "#f59e0b" : "#14b8a6";
const inPlan = (o) => PLAN.some((x) => x.oila == o);

// ---------------- 0. Yuklash ----------------
async function load(promise) {
  $("#prev").innerHTML = `<div class="card loading"><div class="spinner"></div><b>Fayl o'qilmoqda...</b></div>`;
  P = await (await promise).json();
  if (P.xato) { $("#prev").innerHTML = empty("alert", "Xatolik", P.xato); return; }
  $("#fileChip").lastChild.textContent = P.fayl; $("#sinovBanner").classList.toggle("hidden", !P.sinov_fayli);
  const pii = P.ustunlar.filter((c) => c.pii);
  const opts = (r) => Object.entries(P.rollar).map(([k, v]) => `<option value="${k}" ${k == r ? "selected" : ""}>${v}</option>`).join("");
  $("#prev").innerHTML = `<div class="card"><div class="card-h"><div><h3>Fayl tuzilishi: ${P.fayl}</h3><p class="sub">Tizim har bir ustunni qanday tanidi. Noto'g'ri bo'lsa, rolini o'zgartiring. Shaxsiy ustunlar tahlilga kirmaydi.</p></div></div>
    <div class="pv-chips"><div class="pv-chip">${icon("users")}<span><b>${N(P.qatorlar)}</b> xonadon</span></div>
      <div class="pv-chip">${icon("table")}<span><b>${P.ustunlar.length}</b> ustun</span></div>
      <div class="pv-chip ${pii.length ? "alert" : ""}">${icon("fingerprint")}<span><b>${pii.length}</b> ta shaxsiy ustun olib tashlanadi</span></div></div>
    <div class="scroll" style="max-height:60vh"><table><thead><tr><th>Ustun</th><th>Tizimdagi roli</th><th>Bo'sh</th><th>Namuna qiymatlar</th></tr></thead><tbody>
    ${P.ustunlar.map((c) => `<tr><td><b>${c.nom}</b></td><td><select class="csel" data-c="${c.nom}">${opts(c.rol)}</select> ${c.pii ? '<span class="badge b-bad">shaxsiy — olib tashlanadi</span>' : ""}</td>
      <td class="num">${c.bosh || "—"}</td><td class="samples">${c.namuna.join(", ")}</td></tr>`).join("")}</tbody></table></div></div>`;
  $("#go").disabled = false;
}
async function analyse(go = true) {
  if (!P) return;
  const roles = {}; $$("#prev select.csel").forEach((s) => roles[s.dataset.c] = s.value);
  const q = new URLSearchParams({ sid: P.sid, chegara: $("#chegara").value || 650000, rollar: JSON.stringify(roles), vazn: JSON.stringify(VZ || {}) });
  $("#go").disabled = true;
  R = await (await fetch("/api/tahlil?" + q, { method: "POST" })).json();
  $("#go").disabled = false;
  if (R.xato) { toast(R.xato, "alert"); R = null; return; }
  $("#recCount").textContent = R.tavsiyalar.length;
  await loadPlan(); overview(); streets(); recs(); priv();
  toast(`Tahlil ${F(R.soniya, 2)} soniyada bajarildi`);
  if (go) show(1);
}

// ---------------- 1. Umumiy ko'rinish ----------------
function overview() {
  const d = R.panel, k = R.korsatkichlar, top = R.tavsiyalar.filter((r) => r.ball >= 50).length;
  $("#over").innerHTML = `<div class="hero"><div><h2>"Namuna" mahallasi — ${R.sana}</h2><p>${N(d.oilalar)} xonadon, ${N(d.azolar)} kishi · kambag'allik chegarasi ${N(R.chegara)} so'm · tahlil ${F(R.soniya, 2)} s (qo'lda 30–40 daqiqa)</p></div>
      <div class="hk"><div><b>${N(d.kambagal ?? 0)}</b><span>oila chegaradan past</span></div><div><b>${N(d.ishsiz_jami ?? 0)}</b><span>ishsiz a'zo</span></div><div><b>${top}</b><span>ustuvor oila</span></div></div></div>
    <div class="g4">
      <div class="card gauge-card"><h3>Kambag'allik darajasi</h3><p class="sub">chegaradan past xonadonlar</p><div class="chart h160" id="gPov"></div></div>
      <div class="card gauge-card"><h3>Bandlik darajasi</h3><p class="sub">ishlayotgan / mehnatga layoqatli</p><div class="chart h160" id="gEmp"></div></div>
      <div class="card gauge-card"><h3>Yordam qamrovi</h3><p class="sub">kambag'al oilalardan yordam olganlar</p><div class="chart h160" id="gAid"></div></div>
      <div class="card gauge-card"><h3>Reja bajarilishi</h3><p class="sub">${PLAN.length} ta band rejada</p><div class="chart h160" id="gPlan"></div></div>
    </div>
    <div class="g21">
      <div class="card"><h3>Avtomatik xulosalar</h3><p class="sub">Faqat hisoblangan raqamlar asosida</p><div class="ins" style="margin-top:8px">${R.xulosalar.map((x) => `<div>${icon(x.ikonka, 17)}<span>${x.matn}</span></div>`).join("")}</div></div>
      <div class="card"><h3>Tavsiya yo'nalishlari</h3><p class="sub">Bir oila bir nechta yo'nalishga tushishi mumkin</p><div class="chart h260" id="cDir"></div></div>
    </div>
    <div class="g2">
      <div class="card"><h3>Kishi boshiga daromad</h3><p class="sub">Chegaraga nisbatan (1× = ${N(R.chegara)} so'm) · ustunni bosing — shu guruh tavsiyalari</p><div class="chart h260" id="cInc"></div></div>
      ${d.daftar ? `<div class="card"><h3>Daftarlar va olingan yordam</h3><p class="sub">Temir, ayollar va yoshlar daftari</p><div class="chart h260" id="cBook"></div></div>` : ""}
    </div>`;
  const g = (el, v, c, l) => v != null ? Charts.gauge($(el), { value: v, color: c, label: l }) : ($(el).innerHTML = '<p class="sub">ma\'lumot yo\'q</p>');
  g("#gPov", k.kambagallik, "#ef4444", "xonadonlar"); g("#gEmp", k.bandlik, "#0ea5e9", "a'zolar"); g("#gAid", k.yordam_qamrovi, "#f59e0b", "oilalar");
  const done = PLAN.length ? PLAN.filter((x) => x.holat == "bajarildi").length / PLAN.length : 0; g("#gPlan", done, "#14b8a6", "bajarildi");
  Charts.donut($("#cDir"), { items: Object.entries(d.yonalishlar).map(([a, b]) => ({ label: a, value: b, color: DIR[a][0] })), centerLabel: "tavsiya" });
  if (d.daromad_taqsimot) Charts.bars($("#cInc"), { labels: d.daromad_taqsimot.labels, series: [{ name: "Oilalar", data: d.daromad_taqsimot.data, colors: d.daromad_taqsimot.labels.map((_, i) => i < 2 ? "#ef4444" : i < 3 ? "#f59e0b" : "#14b8a6") }], vfmt: N, yfmt: N, onClick: (i) => { if (i < 2) { F_ = { ...F_, dir: "Kambag'allikdan chiqarish" }; show(3); recs(); } } });
  if (d.daftar) Charts.bars($("#cBook"), { horizontal: true, padL: 130, labels: d.daftar.labels, series: [{ name: "Oilalar", data: d.daftar.data, color: "#0ea5e9" }], vfmt: N });
}

// ---------------- 2. Ko'chalar ----------------
function streets() {
  const S = R.kochalar;
  if (!S.length) { $("#streets").innerHTML = empty("map", "Ko'cha ustuni yo'q", "Faylda ko'cha ustuni bo'lsa, ko'chalar kesimi shu yerda chiqadi."); return; }
  const mx = (k) => Math.max(...S.map((s) => s[k] || 0)) || 1;
  const cell = (v, max, col, txt) => `<td class="h" style="background:${col}${Math.round(25 + 200 * (v || 0) / max).toString(16).padStart(2, "0")}">${txt}</td>`;
  $("#streets").innerHTML = `<div class="card"><h3>Ko'chalar issiqlik xaritasi</h3><p class="sub">Rang qanchalik to'q bo'lsa, muammo shunchalik kuchli. Qatorni bosing — shu ko'chadagi tavsiyalar.</p>
    <div class="scroll"><table class="heattbl" style="margin-top:8px"><thead><tr><th>Ko'cha</th><th>Xonadonlar</th><th>Kambag'al ulushi</th><th>Ishsizlik</th><th>Kishi boshiga daromad (mediana)</th><th>Nogironligi borlar</th><th>Ustuvor oilalar</th></tr></thead><tbody>
    ${S.map((s) => `<tr style="cursor:pointer" data-k="${s.kocha}"><td><b>${s.kocha}</b></td><td class="num">${s.oilalar}</td>
      ${cell(s.kambagal_ulush, mx("kambagal_ulush"), "#ef4444", pct(s.kambagal_ulush, 0))}${cell(s.ishsizlik, mx("ishsizlik"), "#0ea5e9", s.ishsizlik != null ? pct(s.ishsizlik, 0) : "—")}
      <td class="num">${s.kishi_boshiga != null ? N(s.kishi_boshiga) : "—"}</td>${cell(s.nogiron, mx("nogiron"), "#8b5cf6", s.nogiron ?? "—")}${cell(s.ustuvor, mx("ustuvor"), "#f59e0b", s.ustuvor)}</tr>`).join("")}</tbody></table></div></div>
    <div class="g2"><div class="card"><h3>Kambag'al xonadonlar ulushi</h3><p class="sub">ko'chalar bo'yicha</p><div class="chart h260" id="cSP"></div></div>
      <div class="card"><h3>Ustuvor oilalar soni</h3><p class="sub">ko'chalar bo'yicha (ball ≥ 50)</p><div class="chart h260" id="cSU"></div></div></div>`;
  Charts.bars($("#cSP"), { horizontal: true, padL: 120, labels: S.map((s) => s.kocha), series: [{ name: "Ulush", data: S.map((s) => s.kambagal_ulush), color: "#ef4444" }], vfmt: (v) => pct(v, 0) });
  const su = [...S].sort((a, b) => b.ustuvor - a.ustuvor);
  Charts.bars($("#cSU"), { horizontal: true, padL: 120, labels: su.map((s) => s.kocha), series: [{ name: "Ustuvor", data: su.map((s) => s.ustuvor), color: "#f59e0b" }], vfmt: N });
  $$("#streets tr[data-k]").forEach((tr) => tr.onclick = () => { F_ = { ...F_, kocha: tr.dataset.k }; show(3); recs(); });
}

// ---------------- 3. Tavsiyalar ----------------
function recs() {
  const kochalar = [...new Set(R.tavsiyalar.map((r) => r.kocha).filter(Boolean))].sort();
  const list = R.tavsiyalar.filter((r) => (F_.dir == "all" || r.yonalishlar.includes(F_.dir)) && (F_.kocha == "all" || r.kocha == F_.kocha) && (!F_.top || r.ball >= 50) && (!F_.q || r.oila.toLowerCase().includes(F_.q.toLowerCase())));
  $("#recs").innerHTML = `<div class="card"><div class="toolbar">
      <select id="fDir"><option value="all">Barcha yo'nalishlar</option>${Object.keys(DIR).map((d) => `<option ${F_.dir == d ? "selected" : ""}>${d}</option>`).join("")}</select>
      <select id="fKocha"><option value="all">Barcha ko'chalar</option>${kochalar.map((k) => `<option ${F_.kocha == k ? "selected" : ""}>${k}</option>`).join("")}</select>
      <label class="row" style="font-size:.84rem;gap:6px"><input type="checkbox" id="fTop" ${F_.top ? "checked" : ""}>faqat ustuvor (≥50)</label>
      <input type="text" id="fQ" placeholder="Oila kodi bo'yicha qidirish" value="${F_.q}">
      <span class="sub" style="margin-left:auto">${list.length} ta oila</span>
      <a class="btn line sm" href="/api/yuklab/${R.sid}/tavsiyalar">${icon("download", 15)}CSV</a></div></div>
    ${list.slice(0, 50).map((r) => `<div class="card rec" data-o="${r.oila}"><div class="score"><span class="sub">${r.oila}</span><b style="color:${scoreColor(r.ball)}">${r.ball}</b>
        <div class="stack">${r.sabab_ball.map((x) => `<i style="width:${x.ball}%;background:${DIR[x.yonalish][0]}"></i>`).join("")}</div><span class="sub">ustuvorlik bali</span></div>
      <div><div class="chips2">${r.yonalishlar.map(dirBadge).join("")}${r.daftar && r.daftar != "yo'q" ? `<span class="badge b-n">${r.daftar}</span>` : ""}${r.kocha ? `<span class="badge b-n">${icon("map", 12)}${r.kocha}</span>` : ""}</div>
        <ul>${r.sabablar.map((s) => `<li>${s}</li>`).join("")}</ul></div>
      <div><div class="act"><b>Tavsiya etilgan harakat:</b><br>${r.harakatlar.join("; ")}${r.olgan_yordam && r.olgan_yordam != "yo'q" ? `<br><span class="sub">Avval olgan yordami: ${r.olgan_yordam}</span>` : ""}</div>
        <div class="row" style="margin-top:8px;gap:6px">${inPlan(r.oila) ? `<span class="badge inplan">${icon("check", 12)}rejada</span>` : `<button class="btn ghost sm addplan" data-o="${r.oila}">${icon("plus", 14)}Rejaga qo'shish</button>`}</div></div></div>`).join("")}
    ${list.length > 50 ? `<p class="sub" style="text-align:center">Yana ${list.length - 50} ta oila — filtrlang yoki CSV faylni yuklab oling.</p>` : ""}`;
  $("#fDir").onchange = (e) => { F_.dir = e.target.value; recs(); };
  $("#fKocha").onchange = (e) => { F_.kocha = e.target.value; recs(); };
  $("#fTop").onchange = (e) => { F_.top = e.target.checked; recs(); };
  $("#fQ").oninput = (e) => { F_.q = e.target.value; clearTimeout(recs._t); recs._t = setTimeout(() => { recs(); $("#fQ").focus(); $("#fQ").setSelectionRange(99, 99); }, 300); };
  $$(".rec").forEach((c) => c.onclick = (e) => { if (!e.target.closest(".addplan")) card(c.dataset.o); });
  $$(".addplan").forEach((b) => b.onclick = () => addPlan(R.tavsiyalar.find((r) => r.oila == b.dataset.o)));
}

// oila kartasi (modal)
async function card(o) {
  const r = R.tavsiyalar.find((x) => x.oila == o), p = r.profil;
  const L = { azo: "a'zo", bola: "bola", pensioner: "pensioner", nogiron: "nogironligi bor", layoqatli: "mehnatga layoqatli", ishlaydi: "ishlaydi", ishsiz: "ishsiz", kishi_boshiga: "kishi boshiga, so'm", tomorqa: "tomorqa, sotix" };
  $("#modalBox").innerHTML = `<div class="card-h"><div><h3 style="font-size:1.2rem">${r.oila} <span style="color:${scoreColor(r.ball)}">· ball ${r.ball}</span></h3>
      <div class="chips2" style="margin-top:6px">${r.yonalishlar.map(dirBadge).join("")}${r.kocha ? `<span class="badge b-n">${r.kocha}</span>` : ""}${r.daftar && r.daftar != "yo'q" ? `<span class="badge b-n">${r.daftar}</span>` : ""}</div></div>
      <button class="icon-btn" id="mClose">${icon("x", 16)}</button></div>
    <div class="prof">${Object.entries(L).filter(([k]) => p[k] != null).map(([k, l]) => `<div><b>${k == "kishi_boshiga" ? N(p[k]) : p[k]}</b>${l}</div>`).join("")}</div>
    <h3>Ball qanday hisoblandi</h3><p class="sub">Har bir belgi qancha ball qo'shdi (qoidalar "Sozlamalar"da)</p>
    <div class="contrib">${r.sabab_ball.map((x) => `<div><span>${x.matn}<i style="width:${Math.min(100, x.ball * 2)}%;background:${DIR[x.yonalish][0]}"></i></span><b class="num" style="text-align:right">+${N(x.ball)}</b></div>`).join("")}</div>
    <div class="act" style="margin-top:14px"><b>Tavsiya etilgan harakat:</b> ${r.harakatlar.join("; ")}${r.olgan_yordam && r.olgan_yordam != "yo'q" ? `<br><span class="sub">Avval olgan yordami: ${r.olgan_yordam}</span>` : ""}</div>
    <div class="row" style="margin-top:14px;justify-content:space-between">
      ${R.ism_bor ? `<span class="namebox" id="mName"><a href="#" id="mReveal">${icon("eye", 13)} Ismni ko'rsatish (faqat shu kompyuterda)</a></span>` : "<span></span>"}
      ${inPlan(o) ? `<span class="badge inplan">${icon("check", 12)}rejada</span>` : `<button class="btn primary sm" id="mPlan">${icon("plus", 15)}Rejaga qo'shish</button>`}</div>
    <p class="hint">${icon("info", 14)}<span>Bu faqat tavsiya. Oila bilan ishlash to'g'risidagi qarorni hokim yordamchisi qabul qiladi.</span></p>`;
  $("#modal").classList.remove("hidden");
  $("#mClose").onclick = () => $("#modal").classList.add("hidden");
  if ($("#mReveal")) $("#mReveal").onclick = async (e) => { e.preventDefault(); const x = await (await fetch(`/api/ism?sid=${R.sid}&oila=${o}`)).json(); $("#mName").innerHTML = `${icon("user", 13)} <b>${x.ism}</b>`; };
  if ($("#mPlan")) $("#mPlan").onclick = async () => { await addPlan(r); card(o); };
}

// ---------------- 4. Simulyator ----------------
function sim() {
  const sl = (id, lab, min, max, step, val, fmt) => `<div class="sl"><div><label class="f" style="margin:0">${lab} <b id="${id}V">${fmt(val)}</b></label><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${val}"></div><input type="number" id="${id}N" value="${val}" step="${step}"></div>`;
  const ish = Math.min(20, R.panel.ishsiz_jami || 0);
  $("#sim").innerHTML = `<div class="g21"><div class="card"><h3>Dastur parametrlari</h3><p class="sub">Ish o'rinlari bandlik yo'nalishidagi eng yuqori ballli oilalarga, subsidiya esa eng kam daromadli oilalarga taqsimlanadi</p>
      ${sl("sIsh", "Yaratiladigan ish o'rinlari", 0, Math.max(10, R.panel.ishsiz_jami || 10), 1, ish, N)}
      ${sl("sMaosh", "O'rtacha oylik maosh, so'm", 500000, 6000000, 50000, 2500000, N)}
      ${sl("sSub", "Subsidiya oladigan oilalar", 0, Math.max(10, R.panel.kambagal || 10), 1, Math.min(30, R.panel.kambagal || 0), N)}
      ${sl("sSum", "Subsidiya miqdori (oyiga, oilaga), so'm", 0, 3000000, 50000, 800000, N)}
      <p class="hint">${icon("info", 14)}<span>Bu dastlabki hisob: haqiqiy natija ish o'rni va subsidiya kimga berilishiga bog'liq.</span></p></div>
    <div class="card"><h3>Natija</h3><p class="sub">Kambag'allik chegarasidan chiqadigan oilalar</p><div id="simRes"></div></div></div>
    <div class="card"><h3>Oldin va keyin</h3><p class="sub">Chegaradan past xonadonlar soni</p><div class="chart h200" id="cSim"></div></div>`;
  ["sIsh", "sMaosh", "sSub", "sSum"].forEach((id) => {
    const r = $("#" + id), n = $("#" + id + "N");
    r.oninput = () => { n.value = r.value; $("#" + id + "V").textContent = N(r.value); runSim(); };
    n.oninput = () => { r.value = n.value; $("#" + id + "V").textContent = N(n.value); runSim(); };
  });
  runSim();
}
async function runSim() {
  clearTimeout(runSim._t);
  runSim._t = setTimeout(async () => {
    const q = new URLSearchParams({ sid: R.sid, ish: $("#sIsh").value, maosh: $("#sMaosh").value, sub: $("#sSub").value, sub_summa: $("#sSum").value });
    const s = await (await fetch("/api/simulyator?" + q, { method: "POST" })).json();
    if (!s || s.xato) return;
    $("#simRes").innerHTML = `<div class="big-num">${N(s.chiqdi)} oila</div><p class="sub">chegaradan chiqadi (dastlabki hisob)</p>
      <table style="margin-top:10px"><tbody><tr><td>Chegaradan past: oldin</td><td class="num"><b>${N(s.oldin)}</b> (${pct(s.oldin_ulush)})</td></tr>
      <tr><td>Chegaradan past: keyin</td><td class="num"><b>${N(s.keyin)}</b> (${pct(s.keyin_ulush)})</td></tr>
      <tr><td>Berilgan ish o'rinlari</td><td class="num">${N(s.ish_berildi)}</td></tr><tr><td>Subsidiya olgan oilalar</td><td class="num">${N(s.subsidiya)}</td></tr>
      <tr><td>Subsidiya xarajati, oyiga</td><td class="num">${N(s.xarajat_oyiga)} so'm</td></tr></tbody></table>`;
    Charts.bars($("#cSim"), { labels: ["Oldin", "Keyin"], series: [{ name: "Chegaradan past", data: [s.oldin, s.keyin], colors: ["#ef4444", "#14b8a6"] }], vfmt: N, yfmt: N });
  }, 150);
}

// ---------------- 5. Ish rejasi ----------------
async function loadPlan() { PLAN = await (await fetch("/api/reja")).json(); $("#planCount").textContent = PLAN.length; }
async function addPlan(r) {
  const y = r.yonalishlar[0];
  await fetch("/api/reja", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ oila: r.oila, yonalish: y, harakat: r.harakatlar[0] || "", masul: "", muddat: "", holat: "yangi", izoh: "", ball: r.ball }) });
  await loadPlan(); toast(`${r.oila} rejaga qo'shildi`); if (R) recs();
}
async function plan() {
  await loadPlan();
  if (!PLAN.length) { $("#plan").innerHTML = empty("clipboard", "Reja hali bo'sh", "\"Tavsiyalar\" bo'limida oilani tanlab \"Rejaga qo'shish\"ni bosing. Rejada faqat oila kodi saqlanadi — ism yo'q."); return; }
  const cnt = HOLAT.map((h) => PLAN.filter((x) => x.holat == h).length);
  $("#plan").innerHTML = `<div class="g4">${["yangi", "jarayonda", "bajarildi"].map((h, i) => `<div class="kpi"><div class="t ${["t-p", "t-o", "t-g"][i]}">${icon(["clipboard", "clock", "check"][i], 21)}</div><div><b>${cnt[i]}</b><span>${h}</span></div></div>`).join("")}
      <div class="kpi"><div class="t t-k">${icon("target", 21)}</div><div><b>${PLAN.length ? pct(cnt[2] / PLAN.length, 0) : "—"}</b><span>bajarilish</span></div></div></div>
    <div class="card"><div class="card-h"><div><h3>Ish rejasi</h3><p class="sub">O'zgarishlar avtomatik saqlanadi (faqat oila kodlari, ismlarsiz)</p></div>
      <a class="btn line sm" id="planCsv">${icon("download", 15)}CSV</a></div>
      <div class="scroll"><table class="plan-table"><thead><tr><th>Oila</th><th>Yo'nalish</th><th>Harakat</th><th>Mas'ul</th><th>Muddat</th><th>Holat</th><th>Izoh</th><th></th></tr></thead><tbody>
      ${PLAN.map((x, i) => `<tr data-i="${i}"><td><b>${x.oila}</b><br><span class="sub">ball ${x.ball}</span></td><td>${DIR[x.yonalish] ? dirBadge(x.yonalish) : x.yonalish}</td>
        <td><input data-k="harakat" value="${x.harakat}"></td><td><input data-k="masul" value="${x.masul}" placeholder="masalan: yoshlar yetakchisi"></td>
        <td><input type="date" data-k="muddat" value="${x.muddat}"></td>
        <td><select data-k="holat" class="st-${x.holat}">${HOLAT.map((h) => `<option ${h == x.holat ? "selected" : ""}>${h}</option>`).join("")}</select></td>
        <td><input data-k="izoh" value="${x.izoh}"></td><td><a class="icon-btn del" data-del="${i}">${icon("trash", 15)}</a></td></tr>`).join("")}</tbody></table></div></div>`;
  $$(".plan-table [data-k]").forEach((el) => el.onchange = async () => {
    const x = PLAN[+el.closest("tr").dataset.i]; x[el.dataset.k] = el.value;
    await fetch("/api/reja", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(x) }); toast("Saqlandi"); plan();
  });
  $$("[data-del]").forEach((b) => b.onclick = async () => { const x = PLAN[+b.dataset.del]; await fetch(`/api/reja?oila=${x.oila}&yonalish=${encodeURIComponent(x.yonalish)}`, { method: "DELETE" }); plan(); });
  $("#planCsv").onclick = () => {
    const rows = [["Oila", "Yo'nalish", "Harakat", "Mas'ul", "Muddat", "Holat", "Izoh"], ...PLAN.map((x) => [x.oila, x.yonalish, x.harakat, x.masul, x.muddat, x.holat, x.izoh])];
    const blob = new Blob(["﻿" + rows.map((r) => r.map((c) => `"${String(c).replace(/"/g, '""')}"`).join(",")).join("\n")], { type: "text/csv" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "ish_rejasi.csv"; a.click();
  };
}

// ---------------- 6. Oylik hisobot ----------------
function report() {
  const d = R.panel, k = R.korsatkichlar, sup = (n) => n > 0 && n < 5 ? "<5" : N(n);
  const st = R.kochalar.slice(0, 8);
  $("#report").innerHTML = `<div class="row" style="justify-content:center"><button class="btn primary" onclick="window.print()">${icon("printer", 16)}Chop etish / PDF ga saqlash</button></div>
    <div class="a4"><h2>"Namuna" mahalla fuqarolar yig'ini</h2><div class="muted">Xonadonlar ro'yxati bo'yicha anonim oylik hisobot · ${R.sana} · MahallaSeyf</div>
      <h4>1. Asosiy ko'rsatkichlar</h4><table><tbody>
        <tr><td>Xonadonlar / aholi</td><td class="num">${N(d.oilalar)} / ${N(d.azolar)}</td></tr>
        <tr><td>Kambag'allik chegarasidan past xonadonlar (chegara ${N(R.chegara)} so'm)</td><td class="num">${sup(d.kambagal)} (${k.kambagallik != null ? pct(k.kambagallik) : "—"})</td></tr>
        <tr><td>Ishsiz mehnatga layoqatli a'zolar / bandlik darajasi</td><td class="num">${sup(d.ishsiz_jami)} / ${k.bandlik != null ? pct(k.bandlik) : "—"}</td></tr>
        <tr><td>Kambag'al oilalardan yordam olganlar</td><td class="num">${k.yordam_qamrovi != null ? pct(k.yordam_qamrovi, 0) : "—"}</td></tr>
        <tr><td>Tavsiya berilgan / ustuvor oilalar</td><td class="num">${sup(R.tavsiyalar.length)} / ${sup(R.tavsiyalar.filter((r) => r.ball >= 50).length)}</td></tr></tbody></table>
      <h4>2. Yo'nalishlar bo'yicha</h4><table><tbody>${Object.entries(d.yonalishlar).map(([a, b]) => `<tr><td>${a}</td><td class="num">${sup(b)}</td></tr>`).join("")}</tbody></table>
      ${st.length ? `<h4>3. Ko'chalar kesimi</h4><table><thead><tr><th>Ko'cha</th><th>Xonadonlar</th><th>Kambag'al ulushi</th><th>Ustuvor oilalar</th></tr></thead><tbody>
        ${st.map((s) => `<tr><td>${s.kocha}</td><td class="num">${sup(s.oilalar)}</td><td class="num">${pct(s.kambagal_ulush, 0)}</td><td class="num">${sup(s.ustuvor)}</td></tr>`).join("")}</tbody></table>` : ""}
      <h4>4. Ish rejasi</h4><table><tbody><tr><td>Rejadagi bandlar</td><td class="num">${PLAN.length}</td></tr>
        ${HOLAT.map((h) => `<tr><td>— ${h}</td><td class="num">${PLAN.filter((x) => x.holat == h).length}</td></tr>`).join("")}</tbody></table>
      <h4>5. Asosiy xulosalar</h4><ul style="font-size:.9rem;line-height:1.6">${R.xulosalar.slice(0, 5).map((x) => `<li>${x.matn}</li>`).join("")}</ul>
      <p style="font-size:.78rem;color:#555">Hisobotda shaxsga doir ma'lumot yo'q; 5 dan kichik sonlar "&lt;5" ko'rinishida yashirilgan.</p>
      <div class="sign"><span>Hokim yordamchisi: ____________</span><span>MFY raisi: ____________</span></div></div>`;
}

// ---------------- 7. Maxfiylik ----------------
function priv() {
  $("#priv").innerHTML = `<div class="g2">
    <div class="card"><h3>Olib tashlangan shaxsiy ma'lumotlar</h3><p class="sub">Tahlil, hisobot va sintetik nusxaga kirmaydi</p>
      <div class="chips2" style="margin-top:8px">${R.olib_tashlandi.map((c) => `<span class="badge b-bad">${icon("x", 12)}${c}</span>`).join("") || "—"}</div>
      <p class="hint">${icon("info", 14)}<span>Oila kodi (Oila-XXXXXX) shu kompyuterdagi maxfiy kalit bilan hisoblanadi: har oy bir xil bo'ladi, lekin koddan ismni tiklab bo'lmaydi.</span></p></div>
    <div class="card"><h3>Ulashiladigan anonim hisobot</h3><p class="sub">Tuman yoki boshqa tashkilot uchun: faqat jami sonlar, 5 dan kichik sonlar yashirilgan</p>
      <a class="btn primary" style="align-self:flex-start;margin-top:10px" href="/api/yuklab/${R.sid}/hisobot">${icon("download", 16)}Anonim hisobot (CSV)</a></div></div>
    <div class="card"><h3>Qayta identifikatsiya xavfi va umumlashtirish</h3><p class="sub">Belgilar birikmasi ${R.kanon.k} tadan kam xonadonda uchrasa, bu xonadonni ro'yxatdan topish oson</p>
      <div class="g2" style="margin-top:8px"><table><thead><tr><th>Qaysi belgilar qoldirilgan</th><th>Xavfli</th><th>Ulushi</th></tr></thead><tbody>
      ${R.kanon_darajalar.map((l) => `<tr><td>${l.daraja}</td><td class="num">${N(l.xavfli)}</td><td><span class="badge ${l.ulush < .05 ? "b-ok" : l.ulush < .3 ? "b-warn" : "b-bad"}">${pct(l.ulush)}</span></td></tr>`).join("")}</tbody></table>
      <div class="chart h200" id="cK"></div></div></div>
    <div class="card"><h3>Adolat tekshiruvi</h3><p class="sub">Tavsiya berilgan oilalar ulushi guruhlar kesimida (umumiy: ${pct(R.adolat.umumiy)}) — keskin farq bo'lsa, qoidalarni qayta ko'ring</p>
      <div class="chart h200" id="cFair"></div></div>
    <div class="card"><div class="card-h"><div><h3>Sintetik nusxa</h3><p class="sub">Haqiqiy oilalarga tegishli bo'lmagan, ammo statistik jihatdan o'xshash jadval — tadqiqotchi yoki dasturchiga berish uchun</p></div>
      <button class="btn primary sm" id="synBtn">${icon("sparkles", 15)}Yaratish</button></div><div id="synRes"></div></div>`;
  Charts.bars($("#cK"), { labels: R.kanon_darajalar.map((_, i) => `${i + 1}-daraja`), series: [{ name: "Xavfli ulush", data: R.kanon_darajalar.map((l) => l.ulush), colors: R.kanon_darajalar.map((l) => l.ulush < .05 ? "#12a189" : l.ulush < .3 ? "#f59e0b" : "#ef4444") }], vfmt: (v) => pct(v), yfmt: (v) => F(v * 100, 0) + "%" });
  const fg = [...(R.adolat.jinsi || []).map((x) => ["Boshliq: " + x.guruh, x.ulush]), ...(R.adolat.kocha || []).map((x) => [x.guruh, x.ulush])];
  Charts.bars($("#cFair"), { labels: fg.map((x) => x[0]), series: [{ name: "Tavsiya ulushi", data: fg.map((x) => x[1]), color: "#14b8a6" }], vfmt: (v) => pct(v, 0), yfmt: (v) => F(v * 100, 0) + "%" });
  $("#synBtn").onclick = async () => {
    $("#synRes").innerHTML = `<div class="loading"><div class="spinner"></div></div>`;
    const s = await (await fetch("/api/sintetik?sid=" + R.sid, { method: "POST" })).json();
    if (s.xato) { $("#synRes").innerHTML = s.xato; return; }
    $("#synRes").innerHTML = `<div class="mets" style="margin-top:6px"><div class="met"><div class="h">Ustunlar o'xshashligi</div><b>${F(s.ustun_oxshashligi, 3)}</b></div>
      <div class="met"><div class="h">Bog'liqliklar</div><b>${F(s.boglanish, 3)}</b></div>
      <div class="met"><div class="h">DCR nisbati</div><b>${F(s.dcr_nisbati, 2)}</b><span class="badge ${s.xavfsiz ? "b-ok" : "b-bad"}">${s.xavfsiz ? "xavfsiz" : "xavf bor"}</span></div>
      <div class="met"><div class="h">Aniq nusxalar</div><b>${pct(s.aniq_nusxa)}</b><small>tabiiy: ${pct(s.tabiiy)}</small></div></div>
      <a class="btn line" style="margin-top:12px;align-self:flex-start" href="/api/yuklab/${R.sid}/sintetik">${icon("download", 15)}Sintetik nusxa (CSV, ${N(s.qatorlar)} qator)</a>`;
  };
}

// ---------------- 8. Sinov rejimi ----------------
async function testPage() {
  const hist = await (await fetch("/api/sinov/natijalar")).json();
  const histT = hist.length ? `<div class="card"><h3>Oldingi sinovlar</h3><table style="margin-top:8px"><thead><tr><th>Sana</th><th>Fayl</th><th>Baholangan</th><th>To'g'ri</th><th>Aniqlik</th><th>Vaqt</th><th>Foydalanuvchi</th></tr></thead><tbody>
    ${hist.map((h) => `<tr><td>${h.sana}</td><td>${h.fayl}${h.sinov_fayli ? ' <span class="badge b-warn">sinov fayli</span>' : ""}</td><td class="num">${h.baholangan}</td><td class="num">${h.togri}</td><td class="num">${h.aniqlik != null ? pct(h.aniqlik) : "—"}</td><td class="num">${h.daqiqa} daq</td><td>${h.foydalanuvchi || "—"}</td></tr>`).join("")}</tbody></table></div>` : "";
  if (!R) { $("#test").innerHTML = need() + histT; return; }
  if (!T) {
    $("#test").innerHTML = `<div class="card testcard"><h3>Tavsiyalarni baholash</h3><p class="sub">Hokim yordamchisi eng yuqori ballli oilalarni birma-bir ko'rib, tavsiya to'g'ri yoki noto'g'ri ekanini belgilaydi. Aniqlik va sarflangan vaqt o'zi hisoblanadi — bu natijalar loyiha ishining 3-bobiga kiradi.</p>
      <div class="two" style="max-width:420px"><div><label class="f">Nechta oila baholanadi</label><input type="number" id="tN" value="20" min="5" max="100"></div></div>
      <button class="btn primary" style="margin-top:14px;align-self:flex-start" id="tGo">${icon("check", 16)}Sinovni boshlash</button></div>` + histT;
    $("#tGo").onclick = async () => { const r = await (await fetch(`/api/sinov/boshlash?sid=${R.sid}&soni=${$("#tN").value}`, { method: "POST" })).json(); T = { list: r.ruyxat, i: 0, t0: Date.now() }; testPage(); };
    return;
  }
  if (T.i < T.list.length) {
    const r = R.tavsiyalar.find((x) => x.oila == T.list[T.i]);
    $("#test").innerHTML = `<div class="card testcard"><div class="card-h"><div><h3>${T.i + 1} / ${T.list.length}: ${r.oila} · ball ${r.ball}</h3><p class="sub">Vaqt: <span class="timer" id="tm"></span></p></div></div>
      <div class="stack">${r.sabab_ball.map((x) => `<i style="width:${x.ball}%;background:${DIR[x.yonalish][0]}"></i>`).join("")}</div>
      <div class="chips2">${r.yonalishlar.map(dirBadge).join("")}</div><ul>${r.sabablar.map((s) => `<li>${s}</li>`).join("")}</ul><div class="act"><b>Tavsiya:</b> ${r.harakatlar.join("; ")}</div>
      ${R.ism_bor ? `<div class="namebox" id="tName"><a href="#" id="tReveal">${icon("eye", 13)} Ismni ko'rsatish</a></div>` : ""}
      <div class="bigbtns"><button class="btn ok" data-v="1">${icon("check", 18)}To'g'ri tavsiya</button><button class="btn no" data-v="0">${icon("x", 18)}Noto'g'ri</button></div></div>`;
    if ($("#tReveal")) $("#tReveal").onclick = async (e) => { e.preventDefault(); const x = await (await fetch(`/api/ism?sid=${R.sid}&oila=${r.oila}`)).json(); $("#tName").innerHTML = `${icon("user", 13)} <b>${x.ism}</b>`; };
    $$(".bigbtns .btn").forEach((b) => b.onclick = async () => { await fetch(`/api/sinov/belgi?sid=${R.sid}&oila=${r.oila}&togri=${b.dataset.v}`, { method: "POST" }); T.i++; testPage(); });
    const tick = () => { const e = $("#tm"); if (!e) return; const s = Math.floor((Date.now() - T.t0) / 1000); e.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; setTimeout(tick, 1000); }; tick();
    return;
  }
  $("#test").innerHTML = `<div class="card testcard"><h3>Sinov yakuni</h3><p class="sub">Foydalanuvchi va fikrni yozing — natija saqlanadi</p>
    <label class="f">Kim sinadi (lavozimi)</label><input type="text" id="tU" placeholder="masalan: hokim yordamchisi">
    <label class="f">Fikr va takliflar</label><textarea id="tF" placeholder="Nimasi foydali, nimani o'zgartirish kerak"></textarea>
    <button class="btn primary" style="margin-top:14px;align-self:flex-start" id="tEnd">${icon("check", 16)}Saqlash</button></div>`;
  $("#tEnd").onclick = async () => {
    const r = await (await fetch(`/api/sinov/yakun?sid=${R.sid}`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ foydalanuvchi: $("#tU").value, fikr: $("#tF").value }) })).json();
    T = null; toast(`Aniqlik ${pct(r.aniqlik)} · ${r.daqiqa} daqiqa`); testPage();
  };
}

// ---------------- 9. Sozlamalar ----------------
async function settings() {
  const w = await (await fetch("/api/vaznlar")).json(), cur = { ...w.vaznlar, ...(VZ || {}) };
  $("#settings").innerHTML = `<div class="card" style="max-width:860px"><h3>Ustuvorlik qoidalari vaznlari</h3><p class="sub">Har bir belgi oila baliga qancha qo'shishini mahalla bilan kelishib belgilang. O'zgarishdan keyin "Qayta hisoblash"ni bosing.</p>
      <table style="margin-top:10px"><thead><tr><th>Qoida</th><th style="width:140px">Ball</th><th style="width:110px">Standart</th></tr></thead><tbody>
      ${Object.entries(w.nomlar).map(([k, l]) => `<tr><td>${l}</td><td><input type="number" class="vz" data-k="${k}" value="${cur[k]}" min="0" max="100" style="width:110px;padding:6px;border:1.5px solid var(--line);border-radius:8px"></td><td class="num sub">${w.vaznlar[k]}</td></tr>`).join("")}</tbody></table>
      <div class="row" style="margin-top:14px;gap:10px"><button class="btn primary" id="vzGo">${icon("refresh", 15)}Qayta hisoblash</button><button class="btn line" id="vzReset">Standartga qaytarish</button></div></div>`;
  $("#vzGo").onclick = async () => { VZ = {}; $$(".vz").forEach((i) => VZ[i.dataset.k] = +i.value); if (!P) return toast("Avval ro'yxatni yuklang", "alert"); await analyse(false); toast("Yangi vaznlar bilan qayta hisoblandi"); };
  $("#vzReset").onclick = () => { VZ = null; settings(); };
}

// ---------------- 10. Yo'riqnoma ----------------
function guide() {
  const fl = [["upload", "t-p", "Yuklash", "Hokim yordamchisi \"Onlayn mahalla\" faylini yuklaydi"], ["fingerprint", "t-k", "Tozalash", "Ism, JSHSHIR, telefon, uy raqami olib tashlanadi"],
    ["grid", "t-g", "Tahlil", "Xulosalar, ko'chalar, adolat va maxfiylik tekshiruvi"], ["target", "t-o", "Tavsiya", "Ustuvor oilalar, izoh va ball tarkibi"],
    ["clipboard", "t-p", "Reja va hisobot", "Simulyator, ish rejasi, oylik hisobot"]];
  $("#flow").innerHTML = fl.map(([i, c, b, t]) => `<div><span class="${c}">${icon(i, 18)}</span><b>${b}</b>${t}</div>`).join("");
}

(() => {
  paintIcons(); guide(); loadPlan();
  $$("#menu a").forEach((a) => a.onclick = () => show(+a.dataset.p));
  const drop = $("#drop"), inp = $("#file");
  drop.onclick = () => inp.click();
  drop.ondragover = (e) => { e.preventDefault(); drop.classList.add("over"); };
  drop.ondragleave = () => drop.classList.remove("over");
  const send = (f) => load(fetch("/api/yuklash?name=" + encodeURIComponent(f.name), { method: "POST", body: f }));
  drop.ondrop = (e) => { e.preventDefault(); drop.classList.remove("over"); if (e.dataTransfer.files[0]) send(e.dataTransfer.files[0]); };
  inp.onchange = () => inp.files[0] && send(inp.files[0]);
  $("#sampleBtn").onclick = () => load(fetch("/api/namuna", { method: "POST" }));
  $("#go").onclick = () => analyse();
  const cr = $("#chegaraR"), cn = $("#chegara"), cv = () => $("#chegaraV").textContent = N(cn.value) + " so'm";
  cr.oninput = () => { cn.value = cr.value; cv(); }; cn.oninput = () => { cr.value = cn.value; cv(); }; cv();
  $("#modal").onclick = (e) => { if (e.target.id == "modal") $("#modal").classList.add("hidden"); };
  document.addEventListener("keydown", (e) => { if (e.key == "Escape") $("#modal").classList.add("hidden"); });
  $("#prev").innerHTML = empty("database", "Mahalla ro'yxatini maxfiy tahlil qiling", "Fayl shu kompyuterdan chiqmaydi. Tizim shaxsiy ma'lumotlarni olib tashlaydi, mahalla holatini tahlil qiladi, qaysi oilaga qanday yordam kerakligini izoh bilan tavsiya qiladi va ish rejasini yuritishga yordam beradi.");
  show(0);
})();
