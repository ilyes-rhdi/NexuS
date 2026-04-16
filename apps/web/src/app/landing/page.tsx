"use client";

import Link from "next/link";
import Image from "next/image";
import { useEffect } from "react";
import { useRouter } from "next/navigation";
import {
  CheckCircle2,
  Brain,
  Microscope,
  Pill,
  FileSearch,
  Zap,
  type LucideIcon,
} from "lucide-react";

import { useAuth } from "@/lib/auth-context";

const navLinks: Array<{ label: string; href: string }> = [
  { label: "Product", href: "#product" },
  { label: "Solutions", href: "#solutions" },
  { label: "Pricing", href: "#pricing" },
];

type AgentCard = {
  icon: LucideIcon;
  title: string;
  desc: string;
};

const agents: AgentCard[] = [
  {
    icon: Microscope,
    title: "Diagnostic Expert",
    desc: "Focuses on differential diagnosis hierarchy, Bayesian probability, and ruling out high-risk pathways.",
  },
  {
    icon: Pill,
    title: "Pharmacology Expert",
    desc: "Analyzes drug-drug interactions, pharmacokinetic profiles, and personalized dosing regimens.",
  },
  {
    icon: FileSearch,
    title: "Pathophysiology Auditor",
    desc: "Connects clinical symptoms to cellular mechanisms to ensure your reasoning is grounded in science.",
  },
];

const features: string[] = [
  "Physiological Engine with 2,000+ variables",
  "NLP-powered verbal patient interviews",
  "Zero-prompt tactile feedback loop",
];

type SecondBrainItem = {
  icon: string;
  label: string;
  desc: string;
};

const secondBrainItems: SecondBrainItem[] = [
  {
    icon: "📊",
    label: "AI-Driven Summaries",
    desc: "Instant synthesis of the latest medical literature applied to your case.",
  },
  {
    icon: "📝",
    label: "Seamless Documentation",
    desc: "Markdown-ready clinical notes that sync across your research devices.",
  },
];

const pricingFeatures: string[] = [
  "Unlimited Clinical Simulations",
  "AI Multi-Agent Reasoning Experts",
  "Smart Library with Unlimited Docs",
  "Structured coach evaluation",
];

const footerLinks: Record<string, Array<{ label: string; href: string }>> = {
  Product: [
    { label: "Features", href: "#product" },
    { label: "Solutions", href: "#solutions" },
    { label: "Pricing", href: "#pricing" },
    { label: "Get started", href: "/signup" },
  ],
  Resources: [
    { label: "Case Studies", href: "#solutions" },
    { label: "White Papers", href: "#product" },
    { label: "Start trial", href: "/signup" },
  ],
  Legal: [
    { label: "Privacy Policy", href: "#footer-scope" },
    { label: "Terms of Service", href: "#footer-scope" },
  ],
  Social: [
    { label: "LinkedIn", href: "#footer-scope" },
    { label: "Email", href: "#footer-scope" },
  ],
};

export default function LandingPage() {
  const router = useRouter();
  const { user, loading } = useAuth();

  const signupHref = user ? "/dashboard" : "/signup";
  const loginHref = user ? "/dashboard" : "/login";

  // Redirect authenticated users to dashboard
  useEffect(() => {
    if (!loading && user) {
      router.replace("/dashboard");
    }
  }, [loading, user, router]);

  return (
    <div className="landing-page">
      {/* Top Navigation */}
      <header className="landing-topbar">
        <div className="landing-topbar__content">
          <div className="landing-topbar__brand">The Clinical Atelier</div>
          <nav className="landing-topbar__nav">
            {navLinks.map((item) => (
              <a key={item.label} href={item.href}>
                {item.label}
              </a>
            ))}
          </nav>
          <Link href={signupHref} className="landing-topbar__cta">
            Start Free Trial
          </Link>
        </div>
      </header>

      {/* Hero Section */}
      <section id="product" className="landing-hero">
        <div className="landing-hero__content">
          <div className="landing-badge">
            <span className="landing-badge__dot" />
            Educational AI workspace
          </div>

          <h1>
            Mastering the Art of{" "}
            <span>Clinical Reasoning</span>
          </h1>

          <p>
            Step into a curated cognitive environment designed for the medical
            elite. Experience high-fidelity simulations guided by specialized AI
            agents.
          </p>

          <div className="landing-hero__ctas">
            <Link href={signupHref} className="landing-cta-primary">
              <Zap size={16} />
              Start free trial
            </Link>
            <Link href={loginHref} className="landing-cta-secondary">
              <span>→</span> Log in
            </Link>
          </div>
        </div>

        <div className="landing-hero__visual">
          <div className="landing-hero__image">
            <Image
              src="https://images.unsplash.com/photo-1559757175-0eb30cd8c063?w=500&h=400&fit=crop"
              alt="Medical intelligence visual"
              width={360}
              height={360}
              priority
            />
          </div>
          <div className="landing-stat-card">
            <div className="landing-stat-badge">
              <span className="landing-stat-badge__dot" />
              <span>Accuracy Rate</span>
            </div>
            <p>
              99.4% Precision validated clinical reasoning benchmarks across 45
              specialties.
            </p>
          </div>
        </div>
      </section>

      {/* Trusted By */}
      <section className="landing-section-content">
        <div className="landing-section">
          <div className="landing-trust-grid">
            <span>Trusted by global medical institutions</span>
            {[
              "JH",
              "MC",
              "HM",
              "ST",
              "OX",
            ].map((logo) => (
              <div key={logo} className="landing-trust-logo" aria-hidden="true">
                {logo}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Immersive Simulations */}
      <section id="solutions" className="landing-solutions">
        <div className="landing-solutions__media">
          <div className="landing-solutions__image landing-solutions__image--wide">
            <Image
              src="https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=600&h=200&fit=crop"
              alt="Clinical simulation"
              width={600}
              height={200}
            />
          </div>
          <div className="landing-solutions__image">
            <Image
              src="https://images.unsplash.com/photo-1530026186672-2cd00ffc50fe?w=300&h=160&fit=crop"
              alt="Medical training"
              width={300}
              height={160}
            />
          </div>
          <div className="landing-solutions__image">
            <Image
              src="https://images.unsplash.com/photo-1559757148-5c350d0d3c56?w=300&h=160&fit=crop"
              alt="Case training"
              width={300}
              height={160}
            />
          </div>
        </div>

        <div className="landing-solutions__content">
          <div className="landing-solutions__accent" />
          <h2>Immersive Medical Simulations</h2>
          <p>
            Our Silent Patient creates dynamic, real-time scenarios that adapt
            to your interventions. The Silent AI Coach observes your
            diagnostic path without interruption, then delivers a structured
            audit after the case concludes.
          </p>
          <ul className="landing-features-list">
            {features.map((feature) => (
              <li key={feature}>
                <CheckCircle2 size={16} />
                {feature}
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* Agents Section */}
      <section className="landing-agents">
        <div className="landing-section">
          <div className="landing-section-header">
            <h2>The Council of Specialized Agents</h2>
            <p>
              Clinical reasoning is not monolithic. We unite specialized
              multi-agent architectures to simulate a high-level consultation
              for every case.
            </p>
          </div>

          <div className="landing-agents-grid">
            {agents.map((agent) => (
              <div key={agent.title} className="landing-agent-card">
                <div className="landing-agent-card__icon">
                  <agent.icon size={20} />
                </div>
                <h3>{agent.title}</h3>
                <p>{agent.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Banner */}
      <section className="landing-section-content">
        <div className="landing-section">
          <div className="landing-banner">
            <div className="landing-banner__content">
              <h2>Synthesized Intelligence</h2>
              <p>
                Watch as agents debate in real-time within your workspace,
                offering conflicting viewpoints to sharpen your critical
                thinking and prevent cognitive bias.
              </p>
              <Link href={signupHref} className="landing-banner__cta">
                Explore Agent Workflows
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Second Brain Section */}
      <section className="landing-atelier">
        <div className="landing-atelier__content">
          <h2>Your Second Brain for Clinical Medicine</h2>
          <p>
            Say goodbye to scattered PDFs and manual summaries. The Clinical
            Atelier automatically indexes your cases, creates AI-driven
            summaries, and maintains a living documentation of your clinical
            growth.
          </p>

          <div className="landing-atelier-items">
            {secondBrainItems.map((item) => (
              <div key={item.label} className="landing-atelier-item">
                <div className="landing-atelier-item__icon">{item.icon}</div>
                <div>
                  <h3>{item.label}</h3>
                  <p>{item.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="landing-atelier__visual">
          <div className="landing-atelier__visual-mockup">
            <div className="landing-atelier__visual-mockup-header">
              <div className="landing-atelier__visual-mockup-dot" />
              <div className="landing-atelier__visual-mockup-dot" />
              <div className="landing-atelier__visual-mockup-dot" />
            </div>
            <div className="landing-atelier__visual-mockup-content">
              <div className="landing-atelier__visual-mockup-line" />
              <div className="landing-atelier__visual-mockup-line" />
              <div className="landing-atelier__visual-mockup-line" />
              <div style={{ marginTop: "1rem" }} />
              <div className="landing-atelier__visual-mockup-highlight">
                <div className="landing-atelier__visual-mockup-highlight-dot" />
                <div className="landing-atelier__visual-mockup-highlight-line" />
              </div>
              <div className="landing-atelier__visual-mockup-line" />
              <div className="landing-atelier__visual-mockup-line" />
            </div>
          </div>
          <div className="landing-atelier__notice">
            <div className="landing-atelier__notice-icon">
              <Brain size={18} />
            </div>
            <strong>AI Summary ready</strong>
            <p>A structured synthesis of your case notes is ready for review.</p>
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section id="pricing" className="landing-pricing">
        <div className="landing-pricing-content">
          <h2>Ready to Refine Your Reasoning?</h2>
          <p>Join thousands of learners elevating their clinical thinking.</p>

          <div className="landing-pricing-card">
            <div className="landing-pricing-tier">Unlimited Access</div>

            <div className="landing-pricing-value">
              <strong>$49</strong>
              <span>/month</span>
            </div>

            <ul className="landing-pricing-features">
              {pricingFeatures.map((feature) => (
                <li key={feature}>
                  <CheckCircle2 size={16} />
                  {feature}
                </li>
              ))}
            </ul>

            <Link href={signupHref} className="landing-pricing-button">
              Start Free Trial
            </Link>

            <div className="landing-pricing-note">
              No credit card required for the first 14 days.
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer id="footer-scope" className="landing-footer">
        <div className="landing-footer__content">
          <div className="landing-footer-grid">
            <div className="landing-footer-section">
              <h3>The Clinical Atelier</h3>
              <p style={{ fontSize: "0.85rem", margin: 0 }}>
                © 2026 The Clinical Atelier. The trusted precision in medical
                education. Empowering clinicians through high-fidelity AI
                simulations and advanced reasoning.
              </p>
            </div>

            {Object.entries(footerLinks).map(([category, links]) => (
              <div key={category} className="landing-footer-section">
                <h3>{category}</h3>
                <ul>
                  {links.map((link) => (
                    <li key={link.label}>
                      <Link href={link.href}>{link.label}</Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>

          <div className="landing-footer-divider" />

          <div className="landing-footer-bottom">
            <p>All rights reserved.</p>
            <p>Built for clinicians and educators.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
