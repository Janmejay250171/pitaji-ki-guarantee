import React, { useEffect, useRef, useState } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  BadgeCheck,
  Banknote,
  Briefcase,
  CheckCircle2,
  Download,
  FileCheck2,
  GraduationCap,
  HeartHandshake,
  Landmark,
  Lock,
  MessageSquare,
  QrCode,
  RotateCcw,
  Send,
  Shield,
  ShieldAlert,
  ShieldCheck,
  ShieldOff,
  Smartphone,
  Sparkles,
  TrendingUp,
  UserCheck,
} from 'lucide-react';

const PERSONAS = [
  {
    id: 'aarav',
    name: 'Aarav Sharma',
    degree: 'B.Tech',
    college: 'NIT Trichy • Computer Science',
    loanAmount: 1200000,
    shortLoan: '₹12L',
    parentName: 'Rajesh Sharma (Father)',
    parentHonorific: 'Pitaji',
    nomineeRelation: 'Father • 100% Loan Lien Priority',
    parentShort: 'Pitaji (Rajesh Sharma)',
    pledgedAsset: "Father's Retirement FD",
    assetDetail: 'SBI Fixed Deposit • ₹15,00,000 Lien Marked',
    policyNumber: 'SBIL-EDU-2026-00482',
  },
  {
    id: 'priya',
    name: 'Priya Nair',
    degree: 'MBA',
    college: 'IIM Kozhikode • Finance',
    loanAmount: 2200000,
    shortLoan: '₹22L',
    parentName: 'Suresh Nair (Father)',
    parentHonorific: 'Pitaji',
    nomineeRelation: 'Father • 100% Loan Lien Priority',
    parentShort: 'Pitaji (Suresh Nair)',
    pledgedAsset: 'Family Home Papers',
    assetDetail: 'Residential Title Deed • Kochi Collateral',
    policyNumber: 'SBIL-EDU-2026-00482',
  },
  {
    id: 'rohan',
    name: 'Rohan Verma',
    degree: 'B.Sc',
    college: 'Delhi University • Data Science',
    loanAmount: 650000,
    shortLoan: '₹6.5L',
    parentName: 'Sunita Verma (Mother)',
    parentHonorific: 'Mummy',
    nomineeRelation: 'Mother • Co-Obligor & Nominee',
    parentShort: 'Mataji (Sunita Verma)',
    pledgedAsset: 'Parent Co-Signer Liability & Linked Family FD',
    assetDetail: 'Up to ₹7.5L Norm • Linked SBI/PO FD ₹8,00,000',
    policyNumber: 'SBIL-EDU-2026-00482',
  },
];

const JOURNEY_STEPS = [
  {
    id: 0,
    label: 'Year 1: Loan Sanctioned',
    shortLabel: 'Year 1: Loan Sanctioned',
    subtitle: 'Moratorium • 100% Unpaid',
    unprotectedSubtitle: 'Moratorium • 100% Unpaid',
    stageLabel: 'Stage 1 • In College (Moratorium)',
    balanceFactor: 1.0,
  },
  {
    id: 1,
    label: 'Year 4: Graduation',
    shortLabel: 'Year 4: Graduation',
    subtitle: 'Moratorium Ends • 100% Unpaid',
    unprotectedSubtitle: 'Moratorium Ends • 100% Unpaid',
    stageLabel: 'Stage 1 • Moratorium Ends',
    balanceFactor: 1.0,
  },
  {
    id: 2,
    label: 'First Salary Day',
    shortLabel: 'First Salary Day',
    subtitle: 'Stage 2 Conversion Trigger',
    unprotectedSubtitle: 'EMI Begins • 100% Unpaid',
    stageLabel: 'Stage 2 • Conversion Trigger',
    balanceFactor: 1.0,
  },
  {
    id: 3,
    label: 'Year 3 of Job (EMIs)',
    shortLabel: 'Year 3 of Job (EMIs)',
    subtitle: '45% Loan Left • Term Active',
    unprotectedSubtitle: '45% Loan Left • Uncovered',
    stageLabel: 'Stage 2 • Post-Conversion EMIs',
    balanceFactor: 0.45,
  },
];

const QR_MATRIX = [
  [1, 1, 1, 0, 1, 0, 1, 1, 1],
  [1, 0, 1, 1, 0, 1, 1, 0, 1],
  [1, 1, 1, 0, 1, 0, 1, 1, 1],
  [0, 1, 0, 1, 1, 1, 0, 1, 0],
  [1, 0, 1, 1, 0, 1, 1, 0, 1],
  [0, 1, 0, 0, 1, 0, 0, 1, 0],
  [1, 1, 1, 0, 1, 1, 1, 0, 1],
  [1, 0, 1, 1, 0, 0, 1, 1, 0],
  [1, 1, 1, 0, 1, 1, 0, 1, 1],
];

const TENURE_OPTIONS = [
  {
    years: 30,
    exitAge: 52,
    ratePerLakh: 11,
    label: '30 Yrs (Till Age 52 — Default)',
    rateLabel: '₹11/Lakh/mo',
  },
  {
    years: 38,
    exitAge: 60,
    ratePerLakh: 14,
    label: '38 Yrs (Till Age 60 — Retirement)',
    rateLabel: '₹14/Lakh/mo',
  },
];

const PERSISTENCY_FACTOR = 0.88;
const STAGE_1_ANNUAL_RATE = 0.00095;

function formatINR(amount) {
  return `₹${Math.round(amount).toLocaleString('en-IN')}`;
}

function CssQrCode() {
  return (
    <div
      className="grid grid-cols-9 gap-0.5 rounded-lg border border-[#142850]/15 bg-white p-1.5 shadow-sm"
      aria-label="DigiLocker Verification QR Code"
    >
      {QR_MATRIX.flatMap((row, rIdx) =>
        row.map((cell, cIdx) => (
          <div
            key={`${rIdx}-${cIdx}`}
            className={`h-1.5 w-1.5 rounded-[1px] ${
              cell === 1 ? 'bg-[#142850]' : 'bg-white'
            }`}
          />
        ))
      )}
    </div>
  );
}

export default function App() {
  const [selectedPersonaId, setSelectedPersonaId] = useState('aarav');
  const [loanAmount, setLoanAmount] = useState(1200000);
  const [currentStep, setCurrentStep] = useState(0);
  const [isShielded, setIsShielded] = useState(false);
  const [salarySimulated, setSalarySimulated] = useState(false);
  const [topUpCover, setTopUpCover] = useState(1200000);
  const [tenureYears, setTenureYears] = useState(30);
  const [planActivated, setPlanActivated] = useState(false);
  const [showToast, setShowToast] = useState(false);
  const [toastContent, setToastContent] = useState({
    title: '',
    subtitle: '',
  });

  const toastTimerRef = useRef(null);

  useEffect(() => {
    return () => {
      if (toastTimerRef.current) {
        clearTimeout(toastTimerRef.current);
      }
    };
  }, []);

  const selectedPersona =
    PERSONAS.find((p) => p.id === selectedPersonaId) || PERSONAS[0];
  const stepMeta = JOURNEY_STEPS[currentStep];

  const isFirstSalaryStep = currentStep === 2;
  const isRepaymentStep = currentStep === 3;
  const outstandingBalance = Math.round(loanAmount * stepMeta.balanceFactor);

  const activeCoverAmount =
    isShielded &&
    (isRepaymentStep || (isFirstSalaryStep && (salarySimulated || planActivated)))
      ? topUpCover
      : outstandingBalance;

  const activeTenure =
    TENURE_OPTIONS.find((t) => t.years === tenureYears) || TENURE_OPTIONS[0];
  const monthlyPremium = Math.round(
    (topUpCover / 100000) * activeTenure.ratePerLakh
  );
  const monthlyPremiumWithGst = Math.round(monthlyPremium * 1.18);
  const annualPremium = monthlyPremium * 12;
  const retailLTV = Math.round(
    annualPremium * activeTenure.years * PERSISTENCY_FACTOR
  );
  const stage1MonthlyCost = Math.max(
    45,
    Math.round((loanAmount * STAGE_1_ANNUAL_RATE) / 12)
  );
  const isAboveCollateralThreshold = loanAmount > 750000;
  const topUpMultiplier = (topUpCover / loanAmount).toFixed(1);

  const handleSelectPersona = (persona) => {
    setSelectedPersonaId(persona.id);
    setLoanAmount(persona.loanAmount);
    setTopUpCover(persona.loanAmount);
    setPlanActivated(false);
  };

  const handleLoanSliderChange = (nextLoan) => {
    setLoanAmount(nextLoan);
    setTopUpCover((prevTopUp) => {
      const ratio = prevTopUp / loanAmount;
      const scaled = Math.round((nextLoan * ratio) / 50000) * 50000;
      return Math.min(nextLoan * 2, Math.max(nextLoan, scaled));
    });
  };

  const handleStepChange = (stepIndex) => {
    setCurrentStep(stepIndex);
    if (stepIndex < 2) {
      setSalarySimulated(false);
      setPlanActivated(false);
    }
  };

  const handleToggleShield = (shielded) => {
    setIsShielded(shielded);
    if (!shielded) {
      setSalarySimulated(false);
      setPlanActivated(false);
    }
  };

  const handleSimulateSalary = () => {
    if (!isShielded) return;
    setCurrentStep(2);
    setSalarySimulated(true);
  };

  const handleActivatePlan = () => {
    if (!isShielded || !salarySimulated) return;
    setPlanActivated(true);
  };

  const triggerToast = (title, subtitle) => {
    setToastContent({ title, subtitle });
    setShowToast(true);
    if (toastTimerRef.current) {
      clearTimeout(toastTimerRef.current);
    }
    toastTimerRef.current = setTimeout(() => {
      setShowToast(false);
    }, 3200);
  };

  const handleSendWhatsApp = () => {
    if (!isShielded) return;
    triggerToast(
      `Certificate sent to ${selectedPersona.parentHonorific}'s WhatsApp ✓`,
      `DigiLocker copy synced for ${selectedPersona.parentName}`
    );
  };

  const handleDownloadSamplePdf = () => {
    if (!isShielded) return;
    triggerToast(
      `Sample Shield PDF downloaded (${selectedPersona.policyNumber}.pdf) ✓`,
      'IRDAI compliant e-certificate • Verified via DigiLocker'
    );
  };

  const handleResetDemo = () => {
    if (toastTimerRef.current) {
      clearTimeout(toastTimerRef.current);
    }
    setSelectedPersonaId('aarav');
    setLoanAmount(1200000);
    setCurrentStep(0);
    setIsShielded(false);
    setSalarySimulated(false);
    setTopUpCover(1200000);
    setTenureYears(30);
    setPlanActivated(false);
    setShowToast(false);
  };

  const highlightSalaryTrigger = isShielded && isFirstSalaryStep && !salarySimulated;

  return (
    <div className="min-h-screen bg-[#F8FAFC] text-[#142850]">
      {/* Floating WhatsApp Toast */}
      <div
        aria-live="polite"
        className={`fixed bottom-5 right-5 z-50 transition-all duration-300 ${
          showToast
            ? 'translate-y-0 opacity-100'
            : 'pointer-events-none translate-y-4 opacity-0'
        }`}
      >
        <div className="flex items-center gap-3 rounded-2xl border border-[#1B7A56]/30 bg-[#1B7A56] px-4 py-3 text-white shadow-xl">
          <CheckCircle2 className="h-5 w-5 shrink-0" />
          <div>
            <p className="text-sm font-semibold">
              {toastContent.title ||
                `Certificate sent to ${selectedPersona.parentHonorific}'s WhatsApp ✓`}
            </p>
            <p className="text-xs text-white/85">
              {toastContent.subtitle ||
                `DigiLocker copy synced for ${selectedPersona.parentName}`}
            </p>
          </div>
        </div>
      </div>

      {/* 5.1 Header and Persona Presets */}
      <header className="bg-[#142850] text-white shadow-md">
        <div className="mx-auto max-w-7xl px-4 py-5 sm:px-6 lg:px-8">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div className="flex items-start gap-3.5 sm:items-center">
              <div className="flex h-14 w-12 shrink-0 items-center justify-center">
                <img
                  src="/pitaji-shield-crest.png"
                  alt="Pitaji Ki Guarantee Shield Crest"
                  className="h-14 w-auto object-contain drop-shadow-[0_4px_10px_rgba(0,0,0,0.35)]"
                />
              </div>
              <div>
                <div className="flex flex-wrap items-center gap-2.5">
                  <h1 className="text-xl font-bold tracking-tight sm:text-2xl">
                    Pitaji Ki Guarantee
                  </h1>
                  <span className="rounded-full border border-white/20 bg-white/10 px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wider text-white/90">
                    SBI Life IdeationX 3.0
                  </span>
                </div>
                <p className="mt-0.5 text-sm text-white/80">
                  Pitaji ka bojh, ab SBI Life ka bharosa.
                </p>
              </div>
            </div>

            {/* Persona Selector Chips + Reset Demo */}
            <div className="flex flex-col gap-1.5">
              <div className="flex items-center justify-between gap-3">
                <span className="text-[11px] font-semibold uppercase tracking-wider text-white/65">
                  Select Student &amp; Parent Collateral Preset
                </span>
                <button
                  type="button"
                  onClick={handleResetDemo}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-white/20 bg-white/10 px-2.5 py-1 text-[11px] font-semibold text-white/90 transition-all duration-200 hover:bg-white/20 hover:text-white"
                  title="Reset Demo to Default State"
                >
                  <RotateCcw className="h-3 w-3" />
                  Reset Demo
                </button>
              </div>
              <div className="flex flex-wrap gap-2">
                {PERSONAS.map((persona) => {
                  const isActive = persona.id === selectedPersonaId;
                  return (
                    <button
                      key={persona.id}
                      type="button"
                      onClick={() => handleSelectPersona(persona)}
                      className={`flex items-center gap-2 rounded-xl border px-3 py-2 text-left transition-all duration-300 ${
                        isActive
                          ? 'border-white bg-white text-[#142850] shadow-md'
                          : 'border-white/20 bg-white/10 text-white hover:bg-white/20'
                      }`}
                    >
                      <GraduationCap
                        className={`h-4 w-4 shrink-0 ${
                          isActive ? 'text-[#1B7A56]' : 'text-white/80'
                        }`}
                      />
                      <div className="leading-tight">
                        <div className="text-xs font-bold sm:text-sm">
                          {persona.name}
                        </div>
                        <div
                          className={`text-[11px] ${
                            isActive ? 'text-[#142850]/75' : 'text-white/75'
                          }`}
                        >
                          {persona.degree} • {persona.shortLoan} •{' '}
                          {persona.pledgedAsset}
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Regulatory & Institutional Trust Strip */}
      <div className="border-b border-slate-200/80 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-x-6 gap-y-2 px-4 py-2.5 text-[11px] font-semibold text-[#142850]/80 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-center gap-x-5 gap-y-1.5">
            <span className="inline-flex items-center gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5 text-[#1B7A56]" />
              IRDAI Reg. No. 111
            </span>
            <span className="inline-flex items-center gap-1.5">
              <Landmark className="h-3.5 w-3.5 text-[#142850]" />
              SBI Bancassurance Exclusive
            </span>
            <span className="inline-flex items-center gap-1.5">
              <BadgeCheck className="h-3.5 w-3.5 text-[#1B7A56]" />
              DigiLocker &amp; e-NACH Integrated
            </span>
            <span className="inline-flex items-center gap-1.5">
              <FileCheck2 className="h-3.5 w-3.5 text-[#142850]" />
              Tax Benefits u/s 80C &amp; 10(10D)
            </span>
          </div>
          <span className="hidden text-[11px] font-medium text-[#142850]/60 lg:inline">
            Master Policyholder: State Bank of India • Insurer: SBI Life
          </span>
        </div>
      </div>

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6 lg:px-8">
        {/* 5.2 Controls Bar */}
        <section className="rounded-2xl border border-slate-200/80 bg-white p-5 shadow-[0_8px_30px_rgb(20,40,80,0.06)] transition-all duration-300">
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-start">
            {/* Loan Amount Slider */}
            <div className="lg:col-span-4">
              <div className="mb-2 flex items-center justify-between">
                <label
                  htmlFor="loan-slider"
                  className="text-xs font-semibold uppercase tracking-wider text-[#142850]/70"
                >
                  Sanctioned Education Loan
                </label>
                <span className="rounded-lg bg-[#142850]/5 px-2.5 py-1 text-base font-bold tabular-nums text-[#142850]">
                  {formatINR(loanAmount)}
                </span>
              </div>
              <input
                id="loan-slider"
                type="range"
                min={400000}
                max={3000000}
                step={50000}
                value={loanAmount}
                onChange={(e) => handleLoanSliderChange(Number(e.target.value))}
                className="h-2 w-full cursor-pointer appearance-none rounded-lg bg-[#142850]/15"
              />
              <div className="mt-1.5 flex justify-between text-[11px] font-medium text-[#142850]/60">
                <span>₹4,00,000</span>
                <span>Step: ₹50,000</span>
                <span>₹30,00,000</span>
              </div>
            </div>

            {/* 4-Step Journey Scrubber */}
            <div className="lg:col-span-5">
              <div className="mb-2 flex items-center justify-between gap-2">
                <span className="text-xs font-semibold uppercase tracking-wider text-[#142850]/70">
                  Student Lifecycle Scrubber
                </span>
                <span className="text-xs font-semibold text-[#1B7A56]">
                  {isShielded
                    ? stepMeta.stageLabel
                    : currentStep === 3
                      ? 'Repayment • Unprotected Loan'
                      : 'Moratorium • Unprotected Loan'}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-1.5 rounded-xl bg-[#F8FAFC] p-1.5 ring-1 ring-[#142850]/10 sm:grid-cols-4">
                {JOURNEY_STEPS.map((step) => {
                  const isCurrent = step.id === currentStep;
                  return (
                    <button
                      key={step.id}
                      type="button"
                      onClick={() => handleStepChange(step.id)}
                      className={`rounded-lg px-2 py-2 text-center transition-all duration-300 ${
                        isCurrent
                          ? step.id >= 2 && isShielded
                            ? 'bg-[#1B7A56] text-white shadow-sm'
                            : 'bg-[#142850] text-white shadow-sm'
                          : 'text-[#142850]/75 hover:bg-white'
                      }`}
                    >
                      <div className="text-[11px] font-bold leading-tight">
                        {step.shortLabel}
                      </div>
                      <div
                        className={`mt-1 text-[10px] font-medium leading-tight ${
                          isCurrent ? 'text-white/90' : 'text-[#142850]/60'
                        }`}
                      >
                        {step.subtitle}
                      </div>
                    </button>
                  );
                })}
              </div>
              <p className="mt-1.5 text-[11px] leading-snug text-[#142850]/60">
                Per RBI/SBI education loan rules (Course + 1 Yr Moratorium),
                principal stays 100% unpaid during college and amortizes only
                after job EMIs begin.
              </p>
            </div>

            {/* Primary Two-State Toggle */}
            <div className="lg:col-span-3">
              <span className="mb-2 block text-xs font-semibold uppercase tracking-wider text-[#142850]/70">
                Protection Mode
              </span>
              <div className="grid grid-cols-2 gap-1.5 rounded-xl bg-[#F8FAFC] p-1.5 ring-1 ring-[#142850]/10">
                <button
                  type="button"
                  onClick={() => handleToggleShield(false)}
                  className={`rounded-lg px-2.5 py-2 text-xs font-bold transition-all duration-300 ${
                    !isShielded
                      ? 'bg-[#DC2626] text-white shadow-sm'
                      : 'text-[#142850]/70 hover:bg-white'
                  }`}
                >
                  Without Cover
                  <span className="block text-[10px] font-medium opacity-90">
                    Unprotected
                  </span>
                </button>
                <button
                  type="button"
                  onClick={() => handleToggleShield(true)}
                  className={`rounded-lg px-2.5 py-2 text-xs font-bold transition-all duration-300 ${
                    isShielded
                      ? 'bg-[#1B7A56] text-white shadow-sm'
                      : 'text-[#142850]/70 hover:bg-white'
                  }`}
                >
                  Pitaji Ki Guarantee
                  <span className="block text-[10px] font-medium opacity-90">
                    Shielded
                  </span>
                </button>
              </div>
            </div>
          </div>
        </section>

        {/* 5.3 Screen A: Collateral Risk Visualizer + Phone Mockup */}
        <section className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-[#142850]/10 px-3 py-1 text-xs font-bold uppercase tracking-wider text-[#142850]">
                <Shield className="h-3.5 w-3.5" />
                STEP 1 • In College (Group Credit-Life Shield)
              </span>
              <h2 className="mt-1.5 text-lg font-bold text-[#142850] sm:text-xl">
                Parent Collateral Risk Visualizer
              </h2>
            </div>
            <p className="text-xs font-medium text-[#142850]/70">
              Stage 1 Shield Cost:{' '}
              <span className="font-bold tabular-nums text-[#142850]">
                ~{formatINR(stage1MonthlyCost)}/mo
              </span>{' '}
              (~0.09% p.a. bundled in loan EMI)
            </p>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            {/* Large Parent-Asset Card */}
            <div className="lg:col-span-7">
              <div
                className={`flex h-full flex-col justify-between rounded-2xl border-2 p-6 shadow-md transition-all duration-500 ${
                  isShielded
                    ? 'border-[#1B7A56] bg-[#1B7A56] text-white'
                    : 'border-[#DC2626] bg-[#DC2626] text-white'
                }`}
              >
                <div>
                  {/* Status Banner */}
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex items-center gap-3">
                      <div
                        className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-white/15 backdrop-blur-sm ${
                          !isShielded ? 'animate-pulse ring-4 ring-white/30' : ''
                        }`}
                      >
                        {isShielded ? (
                          <ShieldCheck className="h-7 w-7 text-white" />
                        ) : (
                          <AlertTriangle className="h-7 w-7 text-white" />
                        )}
                      </div>
                      <div>
                        <span className="inline-block rounded-full bg-white/20 px-2.5 py-0.5 text-[11px] font-bold uppercase tracking-wider">
                          {stepMeta.label} •{' '}
                          {isShielded
                            ? stepMeta.subtitle
                            : stepMeta.unprotectedSubtitle}
                        </span>
                        <h3 className="mt-1 text-base font-extrabold leading-snug sm:text-lg">
                          {isShielded
                            ? "100% SHIELDED: SBI Life Settles Loan; Parent's Collateral Untouched"
                            : 'AT RISK: Parent Liable for Unpaid Loan'}
                        </h3>
                      </div>
                    </div>
                  </div>

                  {/* Collateral & Loan Balance Inset Card */}
                  <div className="mt-6 grid grid-cols-1 gap-4 rounded-2xl bg-white p-5 text-[#142850] shadow-sm sm:grid-cols-2">
                    <div className="space-y-1">
                      <span className="text-[11px] font-bold uppercase tracking-wider text-[#142850]/60">
                        Pledged Family Collateral
                      </span>
                      <p className="text-lg font-extrabold text-[#142850]">
                        {selectedPersona.pledgedAsset}
                      </p>
                      <p className="text-xs font-medium text-[#142850]/70">
                        {selectedPersona.assetDetail}
                      </p>
                      <p className="text-[11px] font-semibold text-[#142850]/65">
                        {isAboveCollateralThreshold
                          ? 'RBI >₹7.5L Norm: Mandatory Tangible Collateral Lien'
                          : 'RBI ≤₹7.5L Norm: Parent Co-Obligation (No Mandatory Collateral)'}
                      </p>
                      <div className="pt-2">
                        <span
                          className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-bold transition-colors duration-300 ${
                            isShielded
                              ? 'bg-[#1B7A56]/10 text-[#1B7A56]'
                              : 'bg-[#DC2626]/10 text-[#DC2626]'
                          }`}
                        >
                          {isShielded ? (
                            <>
                              <CheckCircle2 className="h-3.5 w-3.5" />
                              Collateral Safe &amp; Unencumbered
                            </>
                          ) : (
                            <>
                              <ShieldAlert className="h-3.5 w-3.5" />
                              Subject to Recovery / Lien Liquidation
                            </>
                          )}
                        </span>
                      </div>
                    </div>

                    <div className="flex flex-col justify-between border-t border-[#142850]/10 pt-4 sm:border-l sm:border-t-0 sm:pl-5 sm:pt-0">
                      <div>
                        <span className="text-[11px] font-bold uppercase tracking-wider text-[#142850]/60">
                          {isShielded &&
                          (isRepaymentStep || (isFirstSalaryStep && planActivated))
                            ? 'Locked Retail Term Cover'
                            : 'Outstanding Loan Exposure'}
                        </span>
                        <div className="mt-1 text-3xl font-extrabold tabular-nums tracking-tight">
                          {isShielded &&
                          (isRepaymentStep || (isFirstSalaryStep && planActivated)) ? (
                            <span className="text-[#1B7A56]">
                              {formatINR(topUpCover)}
                            </span>
                          ) : (
                            <span
                              className={
                                isShielded ? 'text-[#1B7A56]' : 'text-[#DC2626]'
                              }
                            >
                              {formatINR(outstandingBalance)}
                            </span>
                          )}
                        </div>
                        <p className="mt-1 text-xs text-[#142850]/70">
                          {isShielded && isRepaymentStep
                            ? `Remaining Loan: ${formatINR(outstandingBalance)} (45% left) • Term stays locked at 100%–200%`
                            : `Sanctioned Principal: ${formatINR(loanAmount)} (${selectedPersona.name}, ${selectedPersona.degree})`}
                        </p>
                      </div>

                      <div className="mt-3 rounded-xl bg-[#F8FAFC] px-3 py-2 text-xs font-semibold text-[#142850]/80">
                        {isShielded
                          ? isRepaymentStep
                            ? `Term Active: ${formatINR(topUpCover)} cover vs ${formatINR(outstandingBalance)} loan left`
                            : isFirstSalaryStep && planActivated
                              ? `Converted to ${activeTenure.years}-Yr Retail Term (${formatINR(topUpCover)} cover)`
                              : isFirstSalaryStep
                                ? `Ready for ${activeTenure.years}-Year Retail Term Conversion below ↓`
                                : `Stage 1 Shield (~${formatINR(stage1MonthlyCost)}/mo in EMI) • Zero Medicals`
                          : `Co-signer liable: ${selectedPersona.parentName} (${Math.round(stepMeta.balanceFactor * 100)}% unpaid)`}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Behavioral Insight Footer inside Card */}
                <div className="mt-5 flex flex-col gap-2 rounded-xl bg-white/15 px-4 py-3 text-xs sm:flex-row sm:items-center sm:justify-between">
                  <div className="flex items-center gap-2 font-semibold">
                    <HeartHandshake className="h-4 w-4 shrink-0" />
                    <span>
                      {isShielded
                        ? 'SBI is Master Policyholder — parent receives instant peace-of-mind certificate.'
                        : 'Gen Z fear isn’t mortality; it’s seeing Pitaji lose hard-earned retirement assets.'}
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleToggleShield(!isShielded)}
                    className="shrink-0 self-start rounded-lg bg-white px-3 py-1.5 text-xs font-bold text-[#142850] shadow-sm transition-transform duration-200 hover:scale-[1.02] sm:self-auto"
                  >
                    {isShielded ? 'Preview Without Cover' : 'Activate Shield Now →'}
                  </button>
                </div>
              </div>
            </div>

            {/* Phone Mockup: WhatsApp & DigiLocker Guarantee Shield */}
            <div className="lg:col-span-5">
              <div className="mx-auto flex h-full max-w-sm flex-col justify-between rounded-[2rem] border-4 border-[#142850] bg-[#142850] p-3 text-white shadow-xl lg:max-w-none">
                {/* Phone Status Bar */}
                <div className="mb-2 flex items-center justify-between px-3 text-[11px] font-medium text-white/75">
                  <span>9:41 AM</span>
                  <div className="h-3.5 w-20 rounded-full bg-black/40" />
                  <span>5G • 100%</span>
                </div>

                {/* Phone Screen Content */}
                <div className="relative flex flex-1 flex-col justify-between overflow-hidden rounded-[1.4rem] bg-[#F8FAFC] text-[#142850]">
                  {/* Inactive Overlay When Unprotected */}
                  <div
                    aria-hidden={isShielded}
                    className={`absolute inset-0 z-10 flex flex-col items-center justify-center rounded-[1.4rem] bg-[#F8FAFC]/80 p-6 text-center backdrop-blur-[2px] transition-all duration-500 ${
                      isShielded
                        ? 'pointer-events-none opacity-0'
                        : 'opacity-100'
                    }`}
                  >
                    <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-[#142850]/15 bg-white text-[#142850] shadow-md">
                      <ShieldOff className="h-6 w-6 text-[#DC2626]" />
                    </div>
                    <p className="mt-3 max-w-[220px] text-xs font-bold leading-relaxed text-[#142850]">
                      Shield Inactive — Toggle Protection ON to Issue
                      Certificate
                    </p>
                  </div>

                  {/* WhatsApp / DigiLocker Header */}
                  <div className="flex items-center justify-between bg-[#1B7A56] px-4 py-3 text-white">
                    <div className="flex items-center gap-2.5">
                      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-white/20">
                        <ShieldCheck className="h-4 w-4 text-white" />
                      </div>
                      <div>
                        <p className="text-xs font-bold leading-tight">
                          SBI Life • DigiLocker Shield
                        </p>
                        <p className="text-[10px] text-white/85">
                          Official Guarantee Certificate
                        </p>
                      </div>
                    </div>
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-bold uppercase ${
                        isShielded
                          ? 'bg-white text-[#1B7A56]'
                          : 'bg-[#DC2626] text-white'
                      }`}
                    >
                      {isShielded ? 'Verified' : 'Inactive'}
                    </span>
                  </div>

                  {/* Certificate Body */}
                  <div className="space-y-3 p-4">
                    <div
                      className="relative overflow-hidden rounded-xl border-2 border-[#142850]/20 bg-white p-3.5 shadow-sm ring-1 ring-inset ring-[#1B7A56]/15"
                      style={{
                        backgroundImage:
                          'repeating-linear-gradient(45deg, rgba(20,40,80,0.025) 0px, rgba(20,40,80,0.025) 2px, transparent 2px, transparent 8px)',
                      }}
                    >
                      <img
                        src="/pitaji-shield-crest.png"
                        alt=""
                        aria-hidden="true"
                        className="pointer-events-none absolute -bottom-3 -right-2 h-24 w-auto opacity-[0.06] select-none"
                      />
                      <div className="relative flex items-start justify-between gap-2 border-b border-[#142850]/10 pb-2">
                        <div>
                          <p className="text-[10px] font-bold uppercase tracking-wider text-[#142850]/60">
                            SBI Life Insurance Co. Ltd.
                          </p>
                          <p className="text-sm font-extrabold text-[#142850]">
                            Guarantee Shield Certificate
                          </p>
                          <span className="mt-1 inline-block rounded border border-[#1B7A56]/35 bg-[#1B7A56]/10 px-1.5 py-0.5 text-[9px] font-extrabold uppercase tracking-wider text-[#1B7A56]">
                            DIGITALLY SIGNED • IRDAI COMPLIANT
                          </span>
                        </div>
                        <img
                          src="/pitaji-shield-crest.png"
                          alt="Official Guarantee Shield Seal"
                          className={`h-9 w-auto shrink-0 transition-opacity duration-300 ${
                            isShielded ? 'opacity-100' : 'opacity-35 grayscale'
                          }`}
                        />
                      </div>

                      <div className="mt-2.5 grid grid-cols-2 gap-x-3 gap-y-2 text-xs">
                        <div>
                          <span className="block text-[10px] font-semibold uppercase text-[#142850]/55">
                            Student Borrower
                          </span>
                          <span className="font-bold text-[#142850]">
                            {selectedPersona.name}
                          </span>
                        </div>
                        <div>
                          <span className="block text-[10px] font-semibold uppercase text-[#142850]/55">
                            Co-Signer / Nominee
                          </span>
                          <span className="font-bold text-[#142850]">
                            {selectedPersona.parentName}
                          </span>
                          <span className="block text-[10px] font-medium text-[#142850]/65">
                            {selectedPersona.nomineeRelation}
                          </span>
                        </div>
                        <div>
                          <span className="block text-[10px] font-semibold uppercase text-[#142850]/55">
                            Shield Cover Amount
                          </span>
                          <span
                            className={`font-extrabold tabular-nums ${
                              isShielded ? 'text-[#1B7A56]' : 'text-[#DC2626]'
                            }`}
                          >
                            {formatINR(activeCoverAmount)}
                          </span>
                        </div>
                        <div>
                          <span className="block text-[10px] font-semibold uppercase text-[#142850]/55">
                            Policy Number
                          </span>
                          <span className="font-mono text-[11px] font-bold text-[#142850]">
                            {selectedPersona.policyNumber}
                          </span>
                        </div>
                      </div>

                      <div className="mt-3 flex items-center justify-between gap-3 rounded-lg bg-[#F8FAFC] p-2.5 ring-1 ring-[#142850]/10">
                        <div className="space-y-0.5 text-[11px]">
                          <p className="font-bold text-[#142850]">
                            Protected Asset:
                          </p>
                          <p className="font-medium text-[#142850]/75">
                            {selectedPersona.pledgedAsset}
                          </p>
                          <p className="inline-flex items-center gap-1 text-[10px] font-semibold text-[#1B7A56]">
                            <QrCode className="h-3 w-3" />
                            Scan for DigiLocker Vault
                          </p>
                        </div>
                        <CssQrCode />
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-2">
                      <button
                        type="button"
                        disabled={!isShielded}
                        onClick={handleDownloadSamplePdf}
                        className={`flex items-center justify-center gap-1.5 rounded-xl border px-3 py-2.5 text-[11px] font-bold shadow-sm transition-all duration-300 ${
                          isShielded
                            ? 'border-[#142850]/20 bg-white text-[#142850] hover:bg-[#142850]/5'
                            : 'cursor-not-allowed border-slate-200 bg-white/60 text-[#142850]/40 opacity-60'
                        }`}
                      >
                        <Download className="h-3.5 w-3.5 shrink-0" />
                        Download Sample PDF
                      </button>
                      <button
                        type="button"
                        disabled={!isShielded}
                        onClick={handleSendWhatsApp}
                        className={`flex items-center justify-center gap-1.5 rounded-xl px-3 py-2.5 text-[11px] font-bold text-white shadow-sm transition-all duration-300 ${
                          isShielded
                            ? 'bg-[#1B7A56] hover:bg-[#1B7A56]/90'
                            : 'cursor-not-allowed bg-[#142850]/40 opacity-60'
                        }`}
                      >
                        <Send className="h-3.5 w-3.5 shrink-0" />
                        Send WhatsApp Copy
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 5.4 Screen B: First-Salary Zero-Medical Conversion Engine */}
        <section className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-[#1B7A56]/10 px-3 py-1 text-xs font-bold uppercase tracking-wider text-[#1B7A56]">
                <Briefcase className="h-3.5 w-3.5" />
                STEP 2 • First Salary Day (Auto-Conversion to Retail Term)
              </span>
              <h2 className="mt-1.5 text-lg font-bold text-[#142850] sm:text-xl">
                First-Salary Zero-Medical Conversion Engine
              </h2>
            </div>

            {!isShielded && (
              <span className="inline-flex items-center gap-1.5 rounded-full border border-slate-200/80 bg-white px-3 py-1 text-xs font-bold text-[#142850]/75 shadow-sm">
                <Lock className="h-3.5 w-3.5 text-[#DC2626]" />
                Enable &ldquo;Pitaji Ki Guarantee&rdquo; toggle above to unlock
              </span>
            )}
          </div>

          <div
            className={`rounded-2xl border border-slate-200/80 bg-white p-6 shadow-[0_8px_30px_rgb(20,40,80,0.06)] transition-all duration-500 ${
              isShielded
                ? 'opacity-100'
                : 'pointer-events-none select-none opacity-50'
            }`}
          >
            {/* Top Trigger Bar */}
            <div className="flex flex-col gap-4 border-b border-[#142850]/10 pb-5 md:flex-row md:items-center md:justify-between">
              <div className="space-y-1">
                <div className="flex items-center gap-2 text-sm font-bold text-[#142850]">
                  <Smartphone className="h-4 w-4 text-[#1B7A56]" />
                  <span>SBI Savings Account Salary Detection Hook</span>
                </div>
                <p className="text-xs text-[#142850]/70">
                  When {selectedPersona.name}&apos;s first paycheck hits SBI A/C
                  XX4821 (~age 22), the reducing loan cover unlocks lifelong
                  individual term insurance.
                </p>
              </div>

              <button
                type="button"
                disabled={!isShielded}
                onClick={handleSimulateSalary}
                className={`inline-flex shrink-0 items-center justify-center gap-2 rounded-xl px-5 py-3 text-sm font-bold text-white shadow-md transition-all duration-300 ${
                  salarySimulated
                    ? 'bg-[#1B7A56]'
                    : 'bg-[#142850] hover:bg-[#142850]/90'
                } ${
                  highlightSalaryTrigger
                    ? 'animate-pulse ring-4 ring-[#1B7A56]/40'
                    : ''
                }`}
              >
                <Banknote className="h-4 w-4" />
                Simulate First Salary Credit (₹65,000 Credited to SBI A/C)
              </button>
            </div>

            {/* Animated SBI SMS Banner */}
            <div
              className={`grid transition-all duration-500 ${
                salarySimulated
                  ? 'mt-5 grid-rows-[1fr] opacity-100'
                  : 'grid-rows-[0fr] opacity-0'
              }`}
            >
              <div className="overflow-hidden">
                <div className="flex items-start gap-3 rounded-2xl border border-[#1B7A56]/30 bg-[#1B7A56]/10 p-4 text-[#142850]">
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#1B7A56] text-white">
                    <MessageSquare className="h-4 w-4" />
                  </div>
                  <div className="flex-1">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs font-extrabold uppercase tracking-wider text-[#1B7A56]">
                        SBI SMS Alert • A/c XX4821
                      </span>
                      <span className="text-[11px] font-semibold text-[#142850]/60">
                        Just Now • Salary Day Trigger
                      </span>
                    </div>
                    <p className="mt-1 text-sm font-semibold text-[#142850]">
                      Dear Customer, A/c XX4821 credited with Rs.65,000.00
                      (Salary). Your Pitaji Ki Guarantee can now be converted to
                      lifelong cover.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Conversion Card Body */}
            <div className="mt-5 grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-center">
              {/* Left: Guaranteed Benefits & Actuarial Safeguard */}
              <div className="space-y-4 lg:col-span-5">
                <div
                  className={`rounded-2xl border p-4 transition-all duration-500 ${
                    salarySimulated
                      ? 'border-[#1B7A56]/30 bg-[#F8FAFC]'
                      : 'border-[#142850]/10 bg-[#F8FAFC]'
                  }`}
                >
                  <p className="text-xs font-bold uppercase tracking-wider text-[#142850]/65">
                    {salarySimulated
                      ? 'Pre-Approved Conversion Unlocked'
                      : 'Benefits Unlocked on First Salary'}
                  </p>
                  <ul className="mt-3 space-y-2.5">
                    {[
                      '✓ Zero Medical Checkups',
                      '✓ Pre-Approved Insurability',
                      '✓ Locked-In Age-22 Rate',
                    ].map((benefit) => (
                      <li
                        key={benefit}
                        className={`flex items-center gap-2 text-sm font-bold transition-colors duration-300 ${
                          salarySimulated
                            ? 'text-[#1B7A56]'
                            : 'text-[#142850]/60'
                        }`}
                      >
                        <span>{benefit}</span>
                      </li>
                    ))}
                  </ul>
                  <p className="mt-3 border-t border-[#142850]/10 pt-2.5 text-[11px] font-medium text-[#142850]/70">
                    Actuarial Safeguard: Guaranteed-issue base conversion is
                    capped at sanctioned loan ({formatINR(loanAmount)}) and
                    pre-priced against anti-selection.
                  </p>
                </div>
              </div>

              {/* Right: Top-up Slider, Premium & Activate CTA */}
              <div className="lg:col-span-7">
                <div
                  className={`rounded-2xl border p-5 transition-all duration-500 ${
                    salarySimulated
                      ? 'border-[#1B7A56]/30 bg-white shadow-sm'
                      : 'border-[#142850]/10 bg-[#F8FAFC]/60 opacity-65'
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <label
                        htmlFor="topup-slider"
                        className="text-xs font-bold uppercase tracking-wider text-[#142850]/75"
                      >
                        {activeTenure.years}-Year Level Term (Covered from Age 22
                        to Age {activeTenure.exitAge})
                      </label>
                      <p className="text-xs text-[#142850]/65">
                        Scale from 1.0x sanctioned loan ({formatINR(loanAmount)})
                        up to 2.0x ({formatINR(loanAmount * 2)})
                      </p>
                    </div>
                    <div className="text-right">
                      <span className="text-2xl font-extrabold tabular-nums text-[#142850]">
                        {formatINR(topUpCover)}
                      </span>
                      <span className="ml-2 rounded-full bg-[#1B7A56]/10 px-2 py-0.5 text-xs font-bold text-[#1B7A56]">
                        {topUpMultiplier}x Cover
                      </span>
                    </div>
                  </div>

                  {/* Two-Pill Tenure Selector */}
                  <div className="mt-4">
                    <span className="mb-1.5 block text-[11px] font-bold uppercase tracking-wider text-[#142850]/60">
                      Select Term Duration &amp; Exit Age
                    </span>
                    <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                      {TENURE_OPTIONS.map((option) => {
                        const isSelected = tenureYears === option.years;
                        return (
                          <button
                            key={option.years}
                            type="button"
                            disabled={!isShielded || !salarySimulated}
                            onClick={() => setTenureYears(option.years)}
                            className={`flex items-center justify-between rounded-xl border px-3.5 py-2 text-left text-xs transition-all duration-300 ${
                              isSelected
                                ? 'border-[#1B7A56] bg-[#1B7A56]/10 font-bold text-[#142850] shadow-sm'
                                : 'border-slate-200/80 bg-[#F8FAFC] font-semibold text-[#142850]/75 hover:bg-white'
                            } disabled:cursor-not-allowed`}
                          >
                            <span>{option.label}</span>
                            <span
                              className={`rounded-md px-2 py-0.5 text-[11px] font-bold tabular-nums ${
                                isSelected
                                  ? 'bg-[#1B7A56] text-white'
                                  : 'bg-[#142850]/10 text-[#142850]'
                              }`}
                            >
                              {option.rateLabel}
                            </span>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  <div className="mt-4">
                    <input
                      id="topup-slider"
                      type="range"
                      min={loanAmount}
                      max={loanAmount * 2}
                      step={50000}
                      disabled={!isShielded || !salarySimulated}
                      value={topUpCover}
                      onChange={(e) => setTopUpCover(Number(e.target.value))}
                      className="range-emerald h-2 w-full cursor-pointer appearance-none rounded-lg bg-[#1B7A56]/20 disabled:cursor-not-allowed"
                    />
                    <div className="mt-1.5 flex justify-between text-[11px] font-medium text-[#142850]/60">
                      <span>1x Base: {formatINR(loanAmount)}</span>
                      <span>
                        Top-Up Added: {formatINR(topUpCover - loanAmount)}
                      </span>
                      <span>2x Max: {formatINR(loanAmount * 2)}</span>
                    </div>
                  </div>

                  <div className="mt-5 flex flex-col gap-4 rounded-xl bg-[#F8FAFC] p-4 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <span className="text-[11px] font-bold uppercase tracking-wider text-[#142850]/60">
                        Locked-In Age-22 Monthly Premium (Age 22–
                        {activeTenure.exitAge})
                      </span>
                      <div className="flex items-baseline gap-2">
                        <span className="text-2xl font-extrabold tabular-nums text-[#1B7A56]">
                          {formatINR(monthlyPremium)}
                        </span>
                        <span className="text-xs font-semibold tabular-nums text-[#142850]/75">
                          / month (base)
                        </span>
                      </div>
                      <p className="mt-0.5 text-[11px] font-medium tabular-nums text-[#142850]/65">
                        {formatINR(monthlyPremium)}/mo + 18% GST (
                        {formatINR(monthlyPremiumWithGst)}/mo incl. GST) •{' '}
                        {formatINR(annualPremium)}/yr
                      </p>
                    </div>

                    <button
                      type="button"
                      disabled={!isShielded || !salarySimulated || planActivated}
                      onClick={handleActivatePlan}
                      className={`inline-flex items-center justify-center gap-2 rounded-xl px-5 py-3 text-sm font-bold text-white shadow-sm transition-all duration-300 ${
                        planActivated
                          ? 'bg-[#1B7A56]'
                          : salarySimulated && isShielded
                            ? 'bg-[#1B7A56] hover:bg-[#1B7A56]/90'
                            : 'cursor-not-allowed bg-[#142850]/40'
                      }`}
                    >
                      {planActivated ? (
                        <>
                          <CheckCircle2 className="h-4 w-4" />
                          Lifelong Term Plan Active
                        </>
                      ) : (
                        <>
                          Activate Lifelong Term Plan
                          <ArrowRight className="h-4 w-4" />
                        </>
                      )}
                    </button>
                  </div>

                  {/* Celebratory Success Banner */}
                  <div
                    className={`grid transition-all duration-500 ${
                      planActivated
                        ? 'mt-4 grid-rows-[1fr] opacity-100'
                        : 'grid-rows-[0fr] opacity-0'
                    }`}
                  >
                    <div className="overflow-hidden">
                      <div className="flex items-center gap-3 rounded-xl border border-[#1B7A56] bg-[#1B7A56] px-4 py-3 text-white shadow-sm">
                        <Sparkles className="h-5 w-5 shrink-0" />
                        <div>
                          <p className="text-sm font-extrabold">
                            {activeTenure.years}-year term activated (Age 22 to{' '}
                            {activeTenure.exitAge}). Pitaji aur aap, dono
                            protected.
                          </p>
                          <p className="text-xs tabular-nums text-white/90">
                            Individual Level-Term Policy issued for{' '}
                            {formatINR(topUpCover)} • e-NACH auto-debit
                            scheduled on SBI Salary Day.
                          </p>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Compact Benefit Breakdown Comparison Strip */}
            <div className="mt-6 rounded-2xl border border-slate-200/80 bg-[#F8FAFC] p-4">
              <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                <span className="text-xs font-extrabold uppercase tracking-wider text-[#142850]">
                  Why Convert vs. Buying Fresh at Age 22
                </span>
                <span className="text-[11px] font-semibold text-[#1B7A56]">
                  Pre-priced Group-to-Retail Conversion Advantage
                </span>
              </div>
              <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                <div className="rounded-xl border border-slate-200/80 bg-white p-3">
                  <p className="text-[11px] font-bold uppercase tracking-wider text-[#142850]/60">
                    Medical Checkups
                  </p>
                  <p className="mt-1 text-xs font-extrabold text-[#1B7A56]">
                    ✓ Zero Tests (Pre-Approved)
                  </p>
                  <p className="mt-0.5 text-[11px] text-[#142850]/65">
                    vs. Blood + ECG Required (Fresh Policy)
                  </p>
                </div>
                <div className="rounded-xl border border-slate-200/80 bg-white p-3">
                  <p className="text-[11px] font-bold uppercase tracking-wider text-[#142850]/60">
                    Approval Time
                  </p>
                  <p className="mt-1 text-xs font-extrabold text-[#1B7A56]">
                    ✓ Instant (1-Tap on Salary Day)
                  </p>
                  <p className="mt-0.5 text-[11px] text-[#142850]/65">
                    vs. 7–14 Days Underwriting (Fresh Policy)
                  </p>
                </div>
                <div className="rounded-xl border border-slate-200/80 bg-white p-3">
                  <p className="text-[11px] font-bold uppercase tracking-wider text-[#142850]/60">
                    Rate Lock-In
                  </p>
                  <p className="mt-1 text-xs font-extrabold text-[#1B7A56]">
                    ✓ Locked at Age 22 Entry Rate
                  </p>
                  <p className="mt-0.5 text-[11px] text-[#142850]/65">
                    vs. Re-priced on Health History (Fresh Policy)
                  </p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* 5.5 Bottom Executive KPI Strip */}
        <section className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[#142850]/10 px-3 py-1 text-xs font-bold uppercase tracking-wider text-[#142850]">
              EXECUTIVE IMPACT • Boardroom Unit Economics
            </span>
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-[0_8px_30px_rgb(20,40,80,0.06)]">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-[#142850]/60">
                  CAC
                </span>
                <TrendingUp className="h-4 w-4 text-[#1B7A56]" />
              </div>
              <p className="mt-2 text-2xl font-extrabold tabular-nums text-[#142850]">
                ~₹0
              </p>
              <p className="mt-1 text-xs text-[#142850]/70">
                Acquired inside the SBI education loan funnel
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-[0_8px_30px_rgb(20,40,80,0.06)]">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-[#142850]/60">
                  Medical Friction
                </span>
                <FileCheck2 className="h-4 w-4 text-[#1B7A56]" />
              </div>
              <p className="mt-2 text-2xl font-extrabold text-[#142850]">
                Zero Fresh Tests
              </p>
              <p className="mt-1 text-xs text-[#142850]/70">
                Pre-priced guaranteed conversion capped at loan value
              </p>
            </div>

            <div className="rounded-2xl border border-slate-200/80 bg-white p-4 shadow-[0_8px_30px_rgb(20,40,80,0.06)]">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-[#142850]/60">
                  13th-Month Persistency
                </span>
                <UserCheck className="h-4 w-4 text-[#1B7A56]" />
              </div>
              <p className="mt-2 text-2xl font-extrabold tabular-nums text-[#1B7A56]">
                88%+
              </p>
              <p className="mt-1 text-xs text-[#142850]/70">
                e-NACH / SBI salary auto-debit cohort
              </p>
            </div>

            <div className="rounded-2xl border border-[#1B7A56]/30 bg-white p-4 shadow-[0_8px_30px_rgb(20,40,80,0.06)] ring-1 ring-[#1B7A56]/15">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-[#1B7A56]">
                  {activeTenure.years}-Year Retail LTV
                </span>
                <ShieldCheck className="h-4 w-4 text-[#1B7A56]" />
              </div>
              <p className="mt-2 text-2xl font-extrabold tabular-nums text-[#142850] transition-all duration-300">
                {formatINR(retailLTV)}
              </p>
              <p className="mt-1 text-xs tabular-nums text-[#142850]/70">
                {formatINR(annualPremium)}/yr × {activeTenure.years} yrs × 88%
                persistency
              </p>
            </div>
          </div>

          <div className="rounded-xl border border-[#142850]/10 bg-[#142850]/5 px-4 py-2.5 text-center text-xs font-semibold text-[#142850]">
            40,000+ SBI branches hand the Shield to parents; SBI Life&apos;s 3.1
            lakh agents receive warm graduation leads.
          </div>
        </section>

        {/* Footer Disclaimer */}
        <footer className="pb-4 pt-1 text-center text-xs text-[#142850]/55">
          Illustrative prototype. Premiums and persistency are indicative.
        </footer>
      </main>
    </div>
  );
}
