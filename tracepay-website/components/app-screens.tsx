"use client";

import { motion, useReducedMotion } from "framer-motion";

type PhoneFrameProps = {
  children: React.ReactNode;
  className?: string;
  label: string;
  delay: number;
  active: "home" | "budget" | "rewards";
};

const TABS = [
  { id: "home", label: "Home" },
  { id: "budget", label: "Budget" },
  { id: "scan", label: "Scan" },
  { id: "rewards", label: "Rewards" },
  { id: "profile", label: "Profile" },
] as const;

function TabBar({ active }: { active: string }) {
  return (
    <div className="ph-tabs" aria-hidden="true">
      {TABS.map((t) =>
        t.id === "scan" ? (
          <span key={t.id} className="ph-fab">✉</span>
        ) : (
          <span key={t.id} className={`ph-tab ${active === t.id ? "on" : ""}`}>
            <i />
            {t.label}
          </span>
        ),
      )}
    </div>
  );
}

function PhoneFrame({ children, className = "", label, delay, active }: PhoneFrameProps) {
  const reduce = useReducedMotion();

  return (
    <motion.div
      className={`phone ${className}`}
      role="img"
      aria-label={label}
      initial={{ opacity: 0, y: reduce ? 0 : 24 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.25 }}
      transition={{ duration: reduce ? 0 : 0.55, delay: reduce ? 0 : delay, ease: [0.25, 0.1, 0.25, 1] }}
    >
      <div className="pill" />
      <div className="ph-brand" aria-hidden="true">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/tracepay-app-icon.png" alt="" width={22} height={24} />
        TRACEPAY
      </div>
      <div className="ph-body">{children}</div>
      <TabBar active={active} />
    </motion.div>
  );
}

function LeakRow({ icon, name, note, amount, tone }: { icon: string; name: string; note: string; amount: string; tone: "red" | "amber" | "yellow" }) {
  return (
    <div className="ph-card ph-leak">
      <span className={`ph-ico ${tone}`}>{icon}</span>
      <div className="t">
        <b>{name}</b>
        <span>{note}</span>
      </div>
      <em>{amount}</em>
    </div>
  );
}

export function AppScreens() {
  return (
    <div>
      <div className="phones-row" role="group" aria-label="Illustrative TracePay app screens">
        <PhoneFrame
          active="home"
          delay={0}
          label="Illustrative home screen with a financial health score, leaks found and monthly savings"
        >
          <div className="ph-h">Welcome back, Thabo</div>
          <div className="ph-s">Here’s your financial overview</div>
          <div className="ph-card">
            <div className="ph-kicker">▣ Financial health</div>
            <div className="ph-health">
              <div className="ph-ring">
                <svg viewBox="0 0 80 80" aria-hidden="true">
                  <circle cx="40" cy="40" r="34" fill="none" stroke="rgba(255,255,255,0.12)" strokeWidth="7" />
                  <circle cx="40" cy="40" r="34" fill="none" stroke="#FBBF24" strokeWidth="7" strokeLinecap="round" strokeDasharray="213.6" strokeDashoffset="96" transform="rotate(-90 40 40)" />
                </svg>
                <b>55</b>
                <span>FAIR</span>
              </div>
              <div className="ph-stats">
                <div>
                  <span>Leaks found</span>
                  <b className="ph-green">4</b>
                </div>
                <div className="ph-hr" />
                <div>
                  <span>Monthly savings</span>
                  <b className="ph-green">R620</b>
                </div>
              </div>
            </div>
          </div>
          <div className="ph-actions">
            <div className="ph-card"><i>▥</i>Smart Budget</div>
            <div className="ph-card"><i>✉</i>Rescan SMS</div>
            <div className="ph-card"><i>↗</i>History</div>
          </div>
          <div className="ph-row ph-sec"><b>Active leaks</b><span className="ph-link">See all</span></div>
          <div className="ph-m">4 active · R620.00/mo</div>
          <div className="ph-chips">
            <div className="ph-card"><b>Duplicate payment</b><span>Online retail</span><em>-R420.00</em></div>
            <div className="ph-card"><b>Streaming</b><span>Subscription</span><em>-R99.00</em></div>
          </div>
        </PhoneFrame>

        <PhoneFrame
          active="home"
          className="phone-offset"
          delay={0.1}
          label="Illustrative active leaks screen listing leaks by monthly cost"
        >
          <div className="ph-h">Active leaks</div>
          <div className="ph-s">4 active · R620.00/mo</div>
          <LeakRow icon="⧉" name="Duplicate payment" note="Two identical payments to one merchant on the same day" amount="-R420.00" tone="red" />
          <LeakRow icon="↻" name="Streaming subscription" note="Worth reviewing: do you still use it?" amount="-R99.00" tone="amber" />
          <LeakRow icon="♪" name="Music premium" note="You’re paying for 2 music apps" amount="-R72.00" tone="amber" />
          <LeakRow icon="R" name="Higher than usual bank fee" note="Compare monthly account fees" amount="-R29.00" tone="yellow" />
        </PhoneFrame>

        <PhoneFrame
          active="rewards"
          delay={0.2}
          label="Illustrative rewards and recent transactions screen"
        >
          <div className="ph-row ph-sec" style={{ marginTop: 0 }}>
            <div>
              <b style={{ fontSize: 15 }}>Rewards &amp; perks</b>
              <div className="ph-m">240 pts · Earned by stopping leaks</div>
            </div>
            <span className="ph-chip">★ 240 pts</span>
          </div>
          <div className="ph-deals">
            <div className="ph-card"><b>Shoprite</b><span>5% off groceries</span><em>150 pts</em></div>
            <div className="ph-card"><b>Clicks</b><span>R15 off pharmacy</span><em>100 pts</em></div>
          </div>
          <div className="ph-row ph-sec"><b style={{ fontSize: 15 }}>Recent transactions</b><span className="ph-link">View all</span></div>
          <div className="ph-card ph-leak">
            <span className="ph-ico purple">🛒</span>
            <div className="t"><b>Groceries</b><span>Card purchase</span></div>
            <em className="ph-red">-R312.50</em>
          </div>
          <div className="ph-card ph-leak">
            <span className="ph-ico purple">⛽</span>
            <div className="t"><b>Fuel</b><span>Card purchase</span></div>
            <em className="ph-red">-R480.00</em>
          </div>
          <div className="ph-card ph-leak">
            <span className="ph-ico green">↓</span>
            <div className="t"><b>Salary</b><span>Deposit</span></div>
            <em className="ph-green">+R18,500.00</em>
          </div>
        </PhoneFrame>
      </div>
      <p className="fine mt-3">Illustrative app screens with sample data.</p>
    </div>
  );
}
