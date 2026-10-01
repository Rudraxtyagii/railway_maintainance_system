import React from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck, ArrowLeft, Printer, FileText, Lock, Database, Award } from 'lucide-react';

export const PrivacyPolicy = () => {
  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="min-h-screen bg-slate-100 text-slate-800 flex flex-col justify-between selection:bg-rail-800 selection:text-white">
      {/* Official Top Strip */}
      <div className="bg-rail-950 px-4 py-2 border-b border-rail-900 text-[11px] text-slate-300 flex items-center justify-between">
        <div>भारत सरकार | GOVERNMENT OF INDIA • रेल मंत्रालय | MINISTRY OF RAILWAYS</div>
        <div className="font-mono text-amber-400">CRIS • IT SECURITY DIRECTIVE 2026</div>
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
            <span>Print Official Policy</span>
          </button>
        </div>

        {/* Policy Document Card */}
        <div className="bg-white rounded-xl shadow-card border border-slate-200 overflow-hidden">
          {/* Header */}
          <div className="bg-rail-900 text-white p-6 sm:p-8 border-b border-rail-800">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-lg bg-rail-800 border border-rail-700 flex items-center justify-center text-ir-saffron shadow">
                <ShieldCheck className="w-7 h-7" />
              </div>
              <div>
                <span className="text-[11px] font-mono uppercase tracking-wider text-amber-400 font-bold">
                  Centre for Railway Information Systems (CRIS)
                </span>
                <h1 className="text-xl sm:text-2xl font-bold font-mono tracking-tight text-white mt-0.5">
                  Railरखरखाव Operational Privacy & Data Governance Policy
                </h1>
                <p className="text-xs text-slate-300 mt-1">
                  Document Reference: CRIS/NDLS/RB/POL/2026/04 | Effective Date: 01 September 2026
                </p>
              </div>
            </div>
          </div>

          {/* Document Content */}
          <div className="p-6 sm:p-8 space-y-6 text-xs text-slate-700 leading-relaxed">
            {/* Section 1 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <FileText className="w-4 h-4 text-rail-800" />
                <span>1. Regulatory Scope & Legal Governance</span>
              </h2>
              <p>
                The RAILBLOCK platform is an authorized mission-critical enterprise software system designed for the Ministry of Railways, Government of India, operated under the auspices of the Centre for Railway Information Systems (CRIS). This policy establishes data governance, access controls, and information security standards in strict compliance with the <strong>Digital Personal Data Protection (DPDP) Act, 2023</strong>, the <strong>Information Technology Act, 2000</strong>, and <strong>Indian Railways General & Subsidiary Rules (G&SR 1976)</strong>.
              </p>
            </section>

            {/* Section 2 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <Database className="w-4 h-4 text-rail-800" />
                <span>2. Operational Information Collected</span>
              </h2>
              <p>
                RAILBLOCK collects and processes operational data strictly required for the planning, bundling, conflict resolution, and sanctioning of railway track maintenance blocks. This includes:
              </p>
              <ul className="list-disc list-inside space-y-1 pl-2 text-slate-600">
                <li><strong>Personnel & Authentication Data:</strong> Employee ID, CRIS username, designation, division, department clearance, and IP/terminal session tokens.</li>
                <li><strong>Maintenance Requests:</strong> Track defect location (chainage/milepost), work subtype, machine requirements, and track possession durations.</li>
                <li><strong>Timetable & Section Telemetry:</strong> Control Office Application (COA) live train movement streams, Working Time Table (WTT) schedules, and speed restriction registers.</li>
                <li><strong>Permit-to-Work (PTW) Records:</strong> 25kV OHE power block de-energization clearances, section occupancy logs, and earthing confirmations.</li>
              </ul>
            </section>

            {/* Section 3 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <Lock className="w-4 h-4 text-rail-800" />
                <span>3. Role-Based Access Control (RBAC) & Sovereign Isolation</span>
              </h2>
              <p>
                Access to operational block data is strictly compartmentalized based on certified railway personas:
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 font-mono text-[11px] pt-1">
                <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                  <div className="font-bold text-rail-900">PLANNER_ADMIN (Sr. DOM)</div>
                  <div className="text-slate-500 mt-0.5">Full divisional command, conflict resolution, and master corridor publication authority.</div>
                </div>
                <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                  <div className="font-bold text-rail-900">DEPT_ENGINEER (Civil / DEN)</div>
                  <div className="text-slate-500 mt-0.5">Submission and telemetry tracking for permanent way, point machine, and ballast renewal tasks.</div>
                </div>
                <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                  <div className="font-bold text-rail-900">TRD_ENGINEER (Traction)</div>
                  <div className="text-slate-500 mt-0.5">Authoritative signatory for 25kV AC overhead electrification isolation and discharge permits.</div>
                </div>
                <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                  <div className="font-bold text-rail-900">FIELD_CONTROLLER (Station Master)</div>
                  <div className="text-slate-500 mt-0.5">Read-only execution verification and local section block entry / exit clearance.</div>
                </div>
              </div>
            </section>

            {/* Section 4 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <Award className="w-4 h-4 text-rail-800" />
                <span>4. Cryptographic Audit Trail & Data Integrity</span>
              </h2>
              <p>
                Every sanction, modification, and emergency override action recorded within the Human-In-The-Loop (HITL) review module generates an immutable SHA-256 cryptographic signature. Operational logs cannot be deleted, truncated, or modified retroactively. Logs are maintained for a mandatory statutory period of 7 years in accordance with Railway Board Accident Inquiry Regulations.
              </p>
            </section>

            {/* Section 5 */}
            <section className="space-y-2">
              <h2 className="text-sm font-bold text-rail-950 flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-rail-800" />
                <span>5. Prohibition of Third-Party Commercialization</span>
              </h2>
              <p>
                Railway operational data is sovereign property of the Ministry of Railways. Under no circumstances is operational data shared with, sold to, or processed by external commercial entities, advertising platforms, or unauthorized third-party cloud brokers. All data resides within CRIS sovereign data centers in New Delhi and Secunderabad.
              </p>
            </section>

            {/* Section 6 */}
            <section className="space-y-2 pt-2 border-t border-slate-200">
              <h2 className="text-sm font-bold text-rail-950">6. Information Security Officer Contact</h2>
              <p>
                For official inquiries regarding this data governance directive, authorized railway personnel may contact:
              </p>
              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 font-mono text-[11px] space-y-0.5">
                <div>Office of the Chief Information Security Officer (CISO)</div>
                <div>Centre for Railway Information Systems (CRIS)</div>
                <div>Chanakyapuri, New Delhi - 110021, India</div>
                <div className="text-rail-800 font-bold">Email: ciso@cris.org.in | Portal: railblock.cris.in</div>
              </div>
            </section>
          </div>

          {/* Footer Bar */}
          <div className="bg-slate-50 px-6 py-4 border-t border-slate-200 flex flex-wrap items-center justify-between text-[11px] text-slate-500">
            <div>Official Policy ID: CRIS-IR-RB-2026</div>
            <div className="font-mono">Approved by Railway Board IT Directorate</div>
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
