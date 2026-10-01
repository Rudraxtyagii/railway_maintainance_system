import React from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, ArrowLeft, Printer, ShieldAlert, AlertTriangle, CheckSquare, Scale } from 'lucide-react';

export const TermsAndConditions = () => {
  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="min-h-screen bg-slate-100 text-slate-800 flex flex-col justify-between selection:bg-rail-800 selection:text-white">
      {/* Official Top Strip */}
      <div className="bg-rail-950 px-4 py-2 border-b border-rail-900 text-[11px] text-slate-300 flex items-center justify-between">
        <div>भारत सरकार | GOVERNMENT OF INDIA • रेल मंत्रालय | MINISTRY OF RAILWAYS</div>
        <div className="font-mono text-amber-400">CRIS • OPERATIONAL DIRECTIVE G&SR 2026</div>
      </div>

      {/* Main Container */}
      <div className="max-w-4xl mx-auto w-full py-8 px-4 sm:px-6 flex-1">
        {/* Navigation & Action Bar */}
        <div className="flex items-center justify-between mb-6">
          <Link
            to="/login"
            className="inline-flex items-center gap-2 text-xs font-bold text-rail-900 hover:text-rail-700 bg-white px-3 py-2 rounded-lg border border-slate-300 shadow-sm transition-all"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Return to Login</span>
          </Link>

          <button
            onClick={handlePrint}
            className="inline-flex items-center gap-2 text-xs font-bold text-slate-700 hover:text-slate-900 bg-white px-3 py-2 rounded-lg border border-slate-300 shadow-sm transition-all"
          >
            <Printer className="w-4 h-4" />
            <span>Print Official Terms</span>
          </button>
        </div>

        {/* Terms Document Card */}
        <div className="bg-white rounded-xl shadow-card border border-slate-200 overflow-hidden">
          {/* Header */}
          <div className="bg-rail-900 text-white p-6 sm:p-8 border-b border-rail-800">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-rail-800 border border-rail-700 flex items-center justify-center text-ir-saffron shadow">
                <Scale className="w-7 h-7" />
              </div>
              <div>
                <span className="text-[11px] font-mono uppercase tracking-wider text-amber-400 font-bold">
                  Ministry of Railways Operational Mandate
                </span>
                <h1 className="text-xl sm:text-2xl font-bold font-mono tracking-tight text-white mt-0.5">
                  Railरखरखाव Operational Terms & Conditions of Service
                </h1>
                <p className="text-xs text-slate-300 mt-1">
                  Enforceable under Indian Railways Act 1989 & General Rules (G&SR 1976) | Version 3.2
                </p>
              </div>
            </div>
          </div>

          {/* Document Content */}
          <div className="p-6 sm:p-8 space-y-6 text-xs text-slate-700 leading-relaxed">
            {/* Section 1 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-rail-800" />
                <span>1. Legal Binding & Operational Scope</span>
              </h2>
              <p>
                Access to and utilization of the RAILBLOCK Central Block Planning and Optimization Engine is strictly restricted to authorized railway officers, divisional engineers, and section controllers of Indian Railways. Every user accessing this console explicitly agrees to be governed by the <strong>Indian Railways General Rules (1976)</strong>, the <strong>Block Working Manual</strong>, the <strong>AC Traction Manual (ACTM Vol II)</strong>, and the <strong>Indian Railways Permanent Way Manual (IRPWM)</strong>.
              </p>
            </section>

            {/* Section 2 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <ShieldAlert className="w-4 h-4 text-rail-800" />
                <span>2. Absolute Primacy of Human-In-The-Loop (HITL) Authority</span>
              </h2>
              <p>
                In strict adherence to <strong>G&SR Rule 15.06</strong>, mathematical algorithms, Constraint Satisfaction Problem (CSP) solvers, and Graph Neural Networks (ST-GNN) deployed within RAILBLOCK function solely as decision-support instruments.
              </p>
              <div className="p-3 bg-amber-50 rounded-lg border border-amber-200 text-amber-900 font-medium">
                No automated algorithm possesses the authority to autonomously seize physical railway track or de-energize 25kV traction overhead equipment. Final sanction, timing verification, and traffic holding decisions remain the sole statutory responsibility of the Section Controller and Senior Divisional Operations Manager (Sr. DOM).
              </div>
            </section>

            {/* Section 3 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 text-rail-800" />
                <span>3. Uncompromising Safety: Hard Conflicts & PTW Directives</span>
              </h2>
              <p>
                The platform deterministically flags safety violations, including:
              </p>
              <ul className="list-disc list-inside space-y-1 pl-2 text-slate-600">
                <li>Simultaneous conflicting possessions on adjoining lines without certified physical buffer zones.</li>
                <li>Work on OHE masts or cantilevers without verified 25kV Permit-To-Work (PTW) and discharge rod earthing confirmations.</li>
                <li>Possession windows impinging upon high-speed passenger train headways (minimum 15-minute headway buffer).</li>
              </ul>
              <p className="mt-1">
                Attempting to bypass hard safety constraints or falsifying safety permits constitutes a grave operational violation subject to disciplinary action under the <strong>Railway Servants (Discipline and Appeal) Rules, 1968</strong>.
              </p>
            </section>

            {/* Section 4 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <CheckSquare className="w-4 h-4 text-rail-800" />
                <span>4. Credential Security & Multi-Factor Accountability</span>
              </h2>
              <p>
                Every user is allocated a personalized digital persona backed by role-based credentials. Sharing accounts, delegating digital credentials to uncertified personnel, or accessing the portal from unapproved network terminals is strictly prohibited. Session activities are bound to individual personnel identifiers and logged with network telemetry.
              </p>
            </section>

            {/* Section 5 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <Scale className="w-4 h-4 text-rail-800" />
                <span>5. Official Domain & Authorized Channels</span>
              </h2>
              <p>
                RAILBLOCK is accessible only through official government hostnames at <strong>https://railblock.cris.in</strong> and designated Railway RailNet intranet interfaces. Any mirroring, scraping, or external tunneling of this application is an offense under Sections 43 and 66 of the Information Technology Act.
              </p>
            </section>

            {/* Section 6 */}
            <section className="space-y-2 pt-2 border-t border-slate-200">
              <h2 className="text-sm font-bold text-rail-950">6. Operational Inquiries & Divisional Support</h2>
              <p>
                For questions regarding operational protocol interpretation or block sanction authorization matrix:
              </p>
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 font-mono text-[11px] space-y-0.5">
                <div>Traffic Planning & Block Operations Directorate</div>
                <div>Railway Board, Rail Bhawan, New Delhi - 110001</div>
                <div className="text-rail-800 font-bold">Email: traffic.planning@rb.railnet.gov.in | Portal: railblock.cris.in</div>
              </div>
            </section>
          </div>

          {/* Footer Bar */}
          <div className="bg-slate-50 px-6 py-4 border-t border-slate-200 flex flex-wrap items-center justify-between text-[11px] text-slate-500">
            <div>Mandate Ref: RB/OPERATIONS/BPM-2026</div>
            <div className="font-mono">Ministry of Railways Official Regulation</div>
          </div>
        </div>
      </div>

      {/* Page Footer */}
      <footer className="bg-rail-950 text-slate-400 py-4 px-4 text-center text-xs border-t border-rail-900">
        <div className="max-w-4xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>Railरखरखाव • Ministry of Railways, Government of India</span>
          <div className="flex items-center gap-4 text-[11px]">
            <Link to="/privacy-policy" className="hover:text-white transition-colors">Privacy Policy</Link>
            <span>•</span>
            <Link to="/terms-and-conditions" className="hover:text-white transition-colors">Terms of Service</Link>
            <span>•</span>
            <span className="font-mono text-amber-400">railblock.cris.in</span>
          </div>
        </div>
      </footer>
    </div>
  );
};
