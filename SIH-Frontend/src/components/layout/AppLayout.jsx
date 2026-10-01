import React from 'react';
import { Outlet } from 'react-router-dom';
import { Header } from './Header';
import { Sidebar } from './Sidebar';
import { Breadcrumb } from './Breadcrumb';
import { RailGptWidget } from '../common/RailGptWidget';

export const AppLayout = () => {
  return (
    <div className="min-h-screen flex flex-col bg-slate-100/70 text-slate-800">
      <Header />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <div className="flex-1 flex flex-col min-w-0 overflow-y-auto">
          <Breadcrumb />
          <main className="flex-1 p-6 md:p-8">
            <Outlet />
          </main>
          {/* Official Indian Railways / CRIS Operational Footer */}
          <footer className="bg-white border-t border-slate-200 px-6 py-3 text-[11px] text-slate-500 flex flex-col sm:flex-row items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-rail-950 font-mono">Railरखरखाव v3.0</span>
              <span>•</span>
              <span>Ministry of Railways, Government of India (SIH PS 26027)</span>
            </div>
            <div className="flex items-center gap-3">
              <a href="/privacy-policy" className="hover:text-rail-900 transition-colors">Privacy Policy</a>
              <span>•</span>
              <a href="/terms-and-conditions" className="hover:text-rail-900 transition-colors">Terms & Conditions</a>
              <span>•</span>
              <span className="font-mono text-rail-900 font-medium">railblock.cris.in</span>
            </div>
          </footer>
        </div>
      </div>
      {/* Global Floating RAIL-GPT AI Assistant */}
      <RailGptWidget />
    </div>
  );
};
