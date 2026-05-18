/* ========================================
   Scale Conference — script.js
   Quiz logic integrated with Scout template
   ======================================== */

// ─── Data ───────────────────────────────
const P = [
  { n: "Mindset & Clarity", q: ["Can you explain what your business does and who it serves in one clear sentence?", "Does your business have a distinct brand identity that people remember and trust?", "Have you validated that there is genuine market demand for what you offer at scale?", "Do you have one core focus area where you can be the best, rather than spreading thin?", "Do you operate as the CEO and architect of your business, not just a worker inside it?"] },
  { n: "The Offer & Money", q: ["Is your core offer so compelling that your ideal customer would feel foolish saying no?", "Are you charging based on the transformation you deliver, not just the time you spend?", "Do you understand your cash conversion cycle and have enough cash to fund growth?", "Do you know your profit margins precisely, and are they healthy enough to reinvest?", "Do you track a single key metric that tells you the health of your entire business?"] },
  { n: "Acquisition & Growth", q: ["Do you have at least 2 reliable, repeatable channels for acquiring new customers?", "Is your distribution strategy as strong as your product or service itself?", "Do you have systems in place to retain existing customers and reduce churn?", "Are you consistently creating content that positions you as an authority in your space?", "Do you have active partnerships that give you access to new audiences?"] },
  { n: "Systems & Operations", q: ["Are your core business processes documented so anyone can follow them?", "Have you automated or delegated the low-value tasks that used to consume your time?", "Can you identify the single biggest bottleneck currently limiting your growth?", "Can your business produce consistent results without you being involved in every step?", "Do you make decisions quickly and execute without over-analysing?"] },
  { n: "People & Leadership", q: ["Are you confident every person on your team is the right person in the right seat?", "Have you successfully delegated major responsibilities without micromanaging?", "Does your team share clear values and behaviours that drive performance?", "Are you actively investing in your own growth as a leader?", "Do you have a structured training programme that levels up your team?"] },
  { n: "Legacy & Vision", q: ["Are you achieving disproportionate results relative to the effort you invest?", "Is your business building compounding momentum where each win feeds the next?", "Do you test small ideas before committing large resources to new ventures?", "Has your business survived a serious setback and come out stronger?", "Could your business operate for 30 days without your direct involvement?"] }
];

const QA = [
  ["I struggle to explain it — I give a different answer every time someone asks", "I have a rough explanation but it is long, confusing, or changes depending on who asks", "I have a sentence that works, but it does not clearly say who I serve or what problem I solve", "My sentence is clear and consistent, but most people still need follow-up questions to fully understand", "I can say it in one sentence, people immediately understand it, and they can repeat it back to me"],
  ["My brand is inconsistent — different colours, messages, and tone across platforms", "I have a logo and some visuals, but nothing ties together into a clear, recognisable identity", "My brand looks consistent but does not yet feel distinct or memorable in my market", "People recognise my brand and associate it with a specific thing, but trust is still being built", "My brand is instantly recognisable, trusted, and people recommend it to others without being asked"],
  ["I have not tested this — I am building based on what I think people want", "A few people have shown interest but nobody has paid yet, or I have had only 1–2 sales", "I have paying customers but sales are inconsistent and I am not sure why some people buy and others do not", "I have a steady flow of paying customers and I understand what makes them buy", "I have strong, repeatable demand — customers come back, refer others, and the offer sells itself"],
  ["We offer too many things — I cannot clearly say what we are the best at", "I know what I should focus on, but I keep adding new offers, services, or ideas", "We have a main offer but we regularly get distracted by other opportunities", "We are focused on our core offer and say no to most distractions, but exceptions still creep in", "We are laser-focused on one core thing and it is clearly what we are known for in the market"],
  ["I do almost everything myself — I am the main worker in my own business", "I have started delegating small things, but I am still doing most of the core work", "I have handed off some tasks, but I still get pulled into daily operations regularly", "I mostly work on strategy and direction, but I still get involved in execution more than I should", "I work on the business, not in it — my team handles daily operations and I focus on growth and direction"],
  ["My offer is vague — people are often confused about exactly what they are getting", "My offer is clear but it does not feel urgent or different from what competitors offer", "My offer is good, but I still have to do a lot of convincing before people buy", "Most people who hear my offer understand the value, but a few still hesitate without strong reason", "When the right person hears my offer, they say yes quickly — it is hard to argue against it"],
  ["I charge based on how long something takes me or what feels fair for my effort", "I know I should charge more but I am afraid customers will say no", "I have raised my prices before, but I still feel uncertain about whether I am charging the right amount", "My prices reflect the value I deliver, but I have not fully tested how high I can go", "My pricing is based on the transformation I create — customers see it as an investment, not a cost"],
  ["I have never thought about this — I just track whether money is coming in or going out", "I have a rough sense of it, but I have never calculated the exact number of days", "I know my cycle roughly, but I have had cash shortages that surprised me", "I know my cash conversion cycle and I plan around it, but I still experience occasional cash crunches", "I know my exact cycle, I manage it actively, and I always have enough cash to fund the next stage of growth"],
  ["I do not know my margins — I track revenue but not profit per offer", "I have a rough idea but I have never calculated it precisely", "I know my margins, but they are thin — not much left after costs", "I know my margins and they are healthy, but I am not consistently reinvesting them into growth", "I know my exact profit per offer, margins are strong, and I reinvest a portion into growth every month"],
  ["I do not track any specific metrics regularly", "I track a few numbers but there are too many — no single one gives me a clear picture", "I have a number I watch, but it is a lagging indicator (like monthly revenue) that tells me after the fact", "I have a key metric I track weekly and it helps me make decisions", "I have one leading metric that tells me in advance where the business is going — and my whole team knows it"],
  ["Most customers find me by word of mouth or luck — I have no repeatable system", "I have one channel that works sometimes, but it is not consistent or predictable", "I have one reliable channel and I am experimenting with a second, but it has not proven itself yet", "I have two channels that bring in customers, but one is significantly stronger than the other", "I have two or more reliable, active channels — if one slows down, the others keep customers coming in"],
  ["There is no clear path — people have to figure out how to buy from me on their own", "People can buy from me, but the process is confusing or involves too many steps", "I have a basic path but it is not consistent — different customers go through different experiences", "My sales path is clear and most people get through it, but some drop off at a specific point I have not fixed", "I have a smooth, documented customer journey — from first contact to payment — and I keep improving it"],
  ["I have no system — once someone buys, I rarely follow up or try to keep them", "I follow up occasionally but it is random, not structured", "I have some retention activities but they are inconsistent and I do not measure how well they work", "I have a structured way to keep customers and I track churn, but I have not fully solved the drop-off problem", "I have a proven retention system — I know my churn rate, I actively work to reduce it, and customers come back"],
  ["I post occasionally but there is no strategy or consistency to it", "I create content sometimes, but I have not yet seen it generate leads or build authority", "I create content regularly, but it is not yet positioning me as a clear expert — it is mostly general or promotional", "My content builds authority and I get regular engagement, but it does not yet consistently convert to leads", "My content positions me as a go-to expert, attracts the right audience, and regularly generates leads and enquiries"],
  ["I have never actively pursued partnerships", "I have had one or two partnerships in the past but nothing ongoing or intentional", "I have some partnerships but they are informal — no clear structure or mutual benefit agreed", "I have a few active partnerships that occasionally send customers my way", "I have structured, ongoing partnerships with businesses that regularly introduce me to new qualified customers"],
  ["Nothing is documented — everything lives in my head", "A few things are written down but most processes still depend on me explaining them each time", "Some core processes are documented, but they are incomplete, outdated, or only I use them", "Most key processes are documented and others follow them, but gaps still exist in some areas", "All core processes are documented, regularly updated, and the team runs them without needing to ask me"],
  ["I still personally handle most tasks, including admin, follow-ups, and routine work", "I have delegated or automated a few small things but I am still doing most repetitive tasks myself", "I have removed myself from some tasks, but new ones keep piling up on my plate", "Most low-value tasks are delegated or automated, but I still get pulled back into them occasionally", "I only do high-value work — low-value and repetitive tasks are either automated or fully owned by my team"],
  ["I feel stuck but I cannot identify exactly what is causing it", "I have a general idea of the problem but I keep working around it rather than solving it directly", "I know what the bottleneck is, but I have not yet taken deliberate action to fix it", "I have identified the bottleneck and I am actively working on it, though it is not resolved yet", "I regularly identify and remove bottlenecks — when one is fixed, I immediately find and address the next one"],
  ["If I am not involved, things fall apart or customers get a worse experience", "A few things run without me, but most customer delivery still depends on my direct involvement", "Some parts run without me, but the quality drops or issues arise when I step back", "The business mostly runs without me and quality is maintained, but I still get pulled in for exceptions", "My business consistently delivers excellent results to customers whether I am involved or not"],
  ["Decisions take weeks or months — I often delay because I want more information or certainty", "I make some decisions quickly, but big or expensive ones stall for a long time", "I have a sense of urgency, but my team is not aligned — decisions slow down because of too many opinions", "Most decisions are made within a reasonable time frame, but we occasionally over-analyse and lose momentum", "We have a clear decision-making process — decisions are made fast, ownership is assigned, and we move"],
  ["I have the wrong people in some roles, or I have kept people who are clearly not performing", "Some team members are great but others are in roles that do not suit them and I have not addressed it", "Most people are in the right roles but I have one or two situations I have been avoiding", "My team is mostly well-placed and performing, but I know there are small gaps I have not fully resolved", "Every person on my team is the right fit for their role — I address performance issues quickly and honestly"],
  ["I delegate tasks but I always check and redo them — I find it hard to fully trust others to own things", "I have given some responsibilities away, but I still step in and take over regularly", "I have delegated some areas but I micromanage more than I should — my team knows I will change things", "My team owns their areas and mostly runs them well, but I still get involved more than necessary sometimes", "I have delegated major areas and I do not interfere — my team owns them, makes decisions, and reports results"],
  ["There are no agreed values or culture standards — everyone operates based on their own assumptions", "We have talked about culture informally, but nothing is written down or consistently practised", "We have defined values but they stay on paper — day-to-day behaviour does not reflect them", "Our values are clear and most of the team lives by them, but they are not consistently reinforced", "Our values are explicit, practised daily, and any behaviour that contradicts them is addressed immediately"],
  ["I have not invested in my own leadership development in the past year", "I occasionally read or listen to something, but it is not intentional or regular", "I invest in my development sometimes, but I do not apply what I learn consistently", "I have a regular learning habit and I apply what I learn, but I do not have a coach or structured accountability", "I invest in myself consistently — through coaching, learning, and seeking feedback — and I apply it in how I lead"],
  ["There is no training or learning structure — team members improve only by accident or on their own", "We have done occasional training, but it is reactive — we only train when a problem shows up", "We have some training activities but they are inconsistent and not tied to business performance goals", "We have a basic training programme and the team is improving, but it is not yet systematic or measured", "We have a structured, regular learning system — the team is visibly growing and it directly improves our results"],
  ["I am working very hard for very little — the effort and the results do not match", "I get reasonable results, but growth is mostly linear — more effort equals slightly more output", "I have some leverage in parts of the business, but overall I am still trading time for money", "I am starting to see multiplied results from some areas — content, systems, or people are working for me", "My business creates significant output without proportional input — systems, content, and people multiply my effort"],
  ["Every month feels like starting from scratch — wins do not compound or connect to each other", "I have occasional good months, but there is no consistent upward trend", "I can see some momentum building, but it is slow and easily disrupted", "My business has a clear upward trend and wins are compounding in at least one or two areas", "My business has a clear flywheel — wins in one area fuel wins in another, and momentum is growing consistently"],
  ["I go all in on new ideas without testing them first — I have lost time or money because of this", "I know I should test first, but I often get excited and skip the testing stage", "I sometimes test ideas small, but I am not consistent about it — it depends on my mood or the idea", "I usually test new ideas before fully committing, but my tests are not always structured or measurable", "I always validate new ideas with a small, deliberate test before scaling — this is a standard practice for me"],
  ["We have not had a major setback, or we are currently going through one and have not recovered", "We have had setbacks but they shook us badly and we have not fully processed what they taught us", "We have recovered from setbacks but we did not deliberately extract lessons or use them to build resilience", "We have survived setbacks and I can clearly say what we learned and how we changed because of them", "Setbacks have made us more resilient — we have systems, mindset, and habits that help us bounce back faster each time"],
  ["If I disappeared for a week, the business would stop functioning entirely", "The business could survive a few days, but major things would fall through without me", "My team could manage the basics for a while, but important decisions and customer issues would stall", "The business could run for 30 days without me, but some things would be handled suboptimally", "My business runs fully without me — my team has the authority, systems, and skills to deliver without my involvement"]
];

const W = [
  ["Write a one-sentence business statement. Clarity is the foundation of everything. If you cannot explain what you do simply, your customers, team, and investors cannot either. A confused customer never buys.", "Audit your brand touchpoints today. Your brand is not your logo — it is the promise people associate with your name. Inconsistent branding erodes trust and makes scaling harder.", "Talk to 10 customers this week and ask why they bought. Product-market fit is the #1 predictor of scale. CB Insights found that 35% of startups fail because there is no market need.", "List everything your business does, then cross out everything except the top 3. Jim Collins calls this the Hedgehog Principle. Businesses that try to do everything end up mediocre at all of it.", "Block 2 hours this week for strategic thinking only — no operations. Alex Hormozi says the CEO's highest-value activity is resource allocation, not task execution."],
  ["Rewrite your offer using the Value Equation. Alex Hormozi's formula: Dream Outcome × Perceived Likelihood of Achievement / Time Delay × Effort. Fix effort and time delay and your offer becomes magnetic.", "Raise your prices by 20% for new customers this month. You are almost certainly undercharging. Higher prices fund better delivery, which creates a virtuous cycle.", "Calculate how many days it takes from spending money to getting paid. Verne Harnish calls cash the oxygen of growth. You can be profitable on paper and bankrupt in reality.", "Calculate your true profit margin on your top 3 products or services. Revenue is vanity, profit is sanity, cash is king. You cannot reinvest what you do not have.", "Identify the ONE number that, if improved, would improve everything else. Jim Collins calls this your \"profit per X.\" Finding it gives you extreme clarity on where to focus daily."],
  ["Map your current customer acquisition channels and rank them by ROI. Most businesses rely on only one channel. If that channel dries up, the business stops.", "Ask: how do customers actually find and buy from me? Map the journey. Reid Hoffman says the best product with the worst distribution loses every time.", "Contact your last 5 lost customers and ask why they left. A 5% increase in retention increases profits by 25–95%. Most businesses chase new customers while the back door is wide open.", "Publish one piece of valuable content this week — video, post, or article. Content is the most scalable salesperson you will ever hire.", "Identify 3 people or businesses who already serve your ideal customer. A single partnership can give you thousands of qualified leads overnight, at zero cost."],
  ["Document your top 3 most repeated processes this week. If it lives in your head, it cannot scale. Every task only you can do is a bottleneck.", "List every task you did yesterday and mark which ones could be done by someone else. Dan Martell: if someone can do a task 80% as well as you, delegate it.", "Ask your team: what is the one thing that slows us down the most? Goldratt's Theory of Constraints says your business is only as fast as its slowest point.", "Run your business for one full day without making a single decision yourself. If it falls apart, you do not have a scalable business — you have a job with overhead.", "Set a 48-hour maximum decision time for any business decision under a certain value. Speed is a competitive advantage. A good decision today beats a perfect decision next month."],
  ["Rate each team member 1–10 on fit. Anyone below 6 needs a conversation. Jim Collins: one bad hire costs you 6+ months of progress.", "Choose one task you currently do and fully hand it to someone else this week. Every task you hold onto is a ceiling on your business.", "Write down 3 non-negotiable values for your team and share them. Peter Drucker said culture eats strategy for breakfast. Implicit values create confusion. Explicit values create alignment.", "Read one leadership book or listen to one leadership podcast this month. Your business will never outgrow you.", "Schedule a 30-minute teaching session with your team this week. Hormozi: your team's learning speed is your growth ceiling."],
  ["Identify one area where you can get 10x output from the same input. Technology, media, and people are the three leverage points available to you right now.", "List your last 5 business wins and ask: what connected them? Jim Collins' Flywheel — Amazon, Vanguard, every great company built one. Find yours.", "Before your next big investment, run a small test first. Collins calls this \"fire bullets, then cannonballs.\" Test small, validate, then go all in.", "Write down the biggest challenge your business has survived and what it taught you. The Stockdale Paradox: confront brutal facts, yet never lose faith.", "Plan a 3-day absence from your business and see what breaks. Freedom is not retirement — it is having a business that creates value whether you are in the room or not."]
];

const descs = [
  "Are you thinking and operating like a true CEO?",
  "Is your offer compelling and your finances fundable?",
  "Can you consistently attract and keep customers?",
  "Can your business run without you in the room?",
  "Do you have the right people growing with you?",
  "Are you building something that lasts?"
];

// Answers array — 30 slots
const A = new Array(30).fill(0);

// ─── Render Phase Grid ──────────────────
// Targets #phases-grid in Scout template
const phasesGrid = document.getElementById('phases-grid');
if (phasesGrid) {
  phasesGrid.innerHTML = P.map((p, i) => `
    <div class="col-md-6 col-lg-4" data-aos="fade-up" data-aos-delay="${(i % 3) * 100 + 100}">
      <div class="phase-card">
        <div class="phase-num">${String(i + 1).padStart(2, '0')}</div>
        <div>
          <h3>${p.n}</h3>
          <p>${descs[i]}</p>
        </div>
      </div>
    </div>
  `).join('');
}

// ─── Scroll Reveal ──────────────────────
// AOS handles most of this via Scout's main.js.
// This observer handles any .rv elements that aren't covered by AOS.
const rvObs = new IntersectionObserver(entries => {
  entries.forEach(x => {
    if (x.isIntersecting) {
      x.target.classList.add('v');
      rvObs.unobserve(x.target);
    }
  });
}, { threshold: 0.12 });

document.querySelectorAll('.rv').forEach(el => rvObs.observe(el));

// ─── Build Question HTML ─────────────────
function buildQuestion(i) {
  const phaseIndex = Math.floor(i / 5);
  const pct = Math.round(((i + 1) / 30) * 100);
  const isLast = i === 29;

  const answersHTML = Array.from({ length: 5 }, (_, v) => `
    <div class="quiz-answer-option ${A[i] === v + 1 ? 'selected' : ''}"
         onclick="selectAnswer(${i}, ${v + 1}, this)">
      <span class="ans-num">${v + 1}</span>
      <span>${QA[i][v]}</span>
    </div>
  `).join('');

  const backBtn = i > 0
    ? `<button class="btn-quiz-back" onclick="goToQuestion(${i - 1})">← Back</button>`
    : `<div></div>`;

  const nextBtn = isLast
    ? `<button class="btn-quiz-finish" id="quiz-next-btn" ${A[i] ? '' : 'disabled'} onclick="showLeadForm()">Get My Results →</button>`
    : `<button class="btn-quiz-next" id="quiz-next-btn" ${A[i] ? '' : 'disabled'} onclick="goToQuestion(${i + 1})">Next →</button>`;

  return `
    <div class="quiz-question">
      <div class="quiz-phase-badge">Phase ${phaseIndex + 1}: ${P[phaseIndex].n}</div>
      <div class="quiz-progress-wrapper">
        <div class="quiz-progress-labels">
          <span>Question ${i + 1} of 30</span>
          <span>${pct}%</span>
        </div>
        <div class="quiz-progress-bar-bg">
          <div class="quiz-progress-bar-fill" style="width:${pct}%"></div>
        </div>
      </div>
      <p class="quiz-question-text">${P[phaseIndex].q[i - phaseIndex * 5]}</p>
      <div class="quiz-answers">${answersHTML}</div>
      <div class="quiz-nav">${backBtn}${nextBtn}</div>
    </div>
  `;
}

// ─── Quiz Control Functions ──────────────
function startQuiz() {
  document.getElementById('qstart').style.display = 'none';
  const wrapper = document.getElementById('qqw');
  wrapper.style.display = 'block';
  wrapper.innerHTML = buildQuestion(0);
  document.getElementById('quiz').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function goToQuestion(i) {
  const wrapper = document.getElementById('qqw');
  wrapper.innerHTML = buildQuestion(i);
  wrapper.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function selectAnswer(i, v, el) {
  A[i] = v;
  el.closest('.quiz-answers').querySelectorAll('.quiz-answer-option').forEach(opt => {
    opt.classList.remove('selected');
  });
  el.classList.add('selected');
  const btn = document.getElementById('quiz-next-btn');
  if (btn) btn.disabled = false;
}

function showLeadForm() {
  document.getElementById('qqw').style.display = 'none';
  const lf = document.getElementById('lf');
  lf.classList.add('active');
  lf.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ─── Form Validation & Submit ───────────
const scoreForm = document.getElementById('sf');
if (scoreForm) {
  scoreForm.addEventListener('submit', function (e) {
    e.preventDefault();
    let valid = true;

    const fields = [
      ['fn', 'fn-e', v => v.trim()],
      ['ln', 'ln-e', v => v.trim()],
      ['em', 'em-e', v => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)],
      ['ph', 'ph-e', v => v.trim()],
      ['bn', 'bn-e', v => v.trim()],
      ['ind', 'ind-e', v => v],
      ['yr', 'yr-e', v => v],
      ['ts', 'ts-e', v => v],
      ['rv', 'rv-e', v => v]
    ];

    fields.forEach(([id, eid, check]) => {
      const el = document.getElementById(id);
      const err = document.getElementById(eid);
      if (!el || !err) return;
      const passed = check(el.value);
      err.classList.toggle('show', !passed);
      el.style.borderColor = passed ? '' : '#f87171';
      if (!passed) valid = false;
    });

    if (valid) showResults();
  });
}

// ─── API Base ────────────────────────────
const API_BASE = 'https://api.thescaleconference.com'; // change to production URL on deploy

// ─── Results ────────────────────────────
function showResults() {
  const name = document.getElementById('fn').value.trim();

  // Transition: hide form, show results
  const lf = document.getElementById('lf');
  lf.classList.remove('active');
  lf.style.display = 'none';

  const res = document.getElementById('res');
  res.classList.add('active');

  // Greeting
  document.getElementById('rg').textContent = `Here are your results, ${name}.`;

  // Phase scores (each out of 25)
  const phaseScores = P.map((_, i) => A.slice(i * 5, i * 5 + 5).reduce((a, b) => a + b, 0));
  const total = phaseScores.reduce((a, b) => a + b, 0);

  // Animate ring
  const circumference = 2 * Math.PI * 90;
  const ring = document.getElementById('ring');
  ring.style.strokeDasharray = circumference;
  ring.style.strokeDashoffset = circumference;
  setTimeout(() => {
    ring.style.strokeDashoffset = circumference - (total / 150) * circumference;
  }, 200);

  // Animate score counter
  let count = 0;
  const increment = Math.max(1, Math.ceil(total / 60));
  const scoreEl = document.getElementById('sn');
  const timer = setInterval(() => {
    count = Math.min(count + increment, total);
    scoreEl.textContent = count;
    if (count >= total) clearInterval(timer);
  }, 25);

  // Determine tier
  const tiers = [
    { max: 60,  label: 'THE FOUNDATION STAGE', emoji: '🔴', color: '#ef4444', message: "Your business has significant gaps across core areas. Focus on Phases 1 and 2 first: clarity, offer, pricing, and cash flow. This is not a bad thing — it means you have enormous upside waiting to be unlocked." },
    { max: 90,  label: 'THE GROWTH STAGE',     emoji: '🟡', color: '#fbbf24', message: "Solid foundations are in place, but critical systems are missing. You know WHAT to do but struggle with HOW. Your biggest gains will come from Phases 3 and 4: acquisition, retention, systems, and operations." },
    { max: 120, label: 'THE SCALE STAGE',       emoji: '🔵', color: '#7b2fff', message: "You're performing well, but specific bottlenecks are holding you back. Focus on your lowest-scoring phase. Phases 5 and 6 will help you build the team, leadership, and leverage needed to break through." },
    { max: 150, label: 'THE FREEDOM STAGE',     emoji: '🟢', color: '#22c55e', message: "You're operating at a high level. Focus on optimisation, not transformation. Identify the 1–2 lowest scores and go deep. Consider The Scale Mastermind for peer-level accountability." }
  ];

  const tier = tiers.find(t => total <= t.max);
  const badge = document.getElementById('tbdg');
  badge.textContent = `${tier.emoji} ${tier.label}`;
  badge.style.cssText = `background:${tier.color}22;color:${tier.color};border:1px solid ${tier.color}55;`;
  document.getElementById('tmsg').textContent = tier.message;

  // Phase breakdown
  const pbd = document.getElementById('pbd');
  if (pbd) {
    pbd.innerHTML = P.map((p, i) => {
      const score = phaseScores[i];
      const pct = Math.round((score / 25) * 100);
      const color = score < 10 ? '#ef4444' : score <= 17 ? '#fbbf24' : '#22c55e';
      return `
        <div class="phase-breakdown-card">
          <div class="phase-name">${p.n}</div>
          <div class="phase-score" style="color:${color}">${score}<span style="font-size:.8rem;opacity:.6;"> / 25</span></div>
          <div class="phase-score-bar">
            <div class="phase-score-bar-fill" style="width:${pct}%;background:${color}"></div>
          </div>
        </div>
      `;
    }).join('');
  }

  // Find weakest phase
  let weakestIndex = 0;
  phaseScores.forEach((s, i) => { if (s < phaseScores[weakestIndex]) weakestIndex = i; });

  // Quick Wins box
  const wbox = document.getElementById('wbox');
  if (wbox) {
    wbox.innerHTML = `
      <h3>⚠️ Your Biggest Opportunity: ${P[weakestIndex].n}</h3>
      <p class="wi">This is where your business is leaking the most potential right now. Here are your 5 Quick Wins to start this week:</p>
      ${W[weakestIndex].map((w, i) => `<div class="qw-item" data-n="${i + 1}.">${w}</div>`).join('')}
    `;
  }

  // Scroll to results
  setTimeout(() => res.scrollIntoView({ behavior: 'smooth', block: 'start' }), 200);

  // ── Save lead to backend ─────────────────
  const leadPayload = {
    first_name:    document.getElementById('fn').value.trim(),
    last_name:     document.getElementById('ln').value.trim(),
    email:         document.getElementById('em').value.trim(),
    phone:         document.getElementById('ph').value.trim(),
    business_name: document.getElementById('bn').value.trim(),
    industry:      document.getElementById('ind').value,
    years_in_biz:  document.getElementById('yr').value,
    team_size:     document.getElementById('ts').value,
    revenue_range: document.getElementById('rv').value,
    answers:       [...A],
    phase_scores:  phaseScores,
    total_score:   total,
    tier:          tier.label,
    weakest_phase: P[weakestIndex].n,
  };

  fetch(API_BASE + '/leads', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(leadPayload),
  })
  .then(r => r.json())
  .then(d => console.log('Lead saved:', d.message))
  .catch(err => console.warn('Lead save failed (non-blocking):', err));
}