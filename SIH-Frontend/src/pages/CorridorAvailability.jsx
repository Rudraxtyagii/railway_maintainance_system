import React, { useState, useEffect } from 'react';
import {
  CalendarDays,
  Train,
  CheckCircle2,
  Clock,
  Layers,
  AlertTriangle,
  ArrowRight,
  Filter,
  Eye,
  Plus,
  ShieldCheck,
  FileText
} from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { StatusBadge } from '../components/common/StatusBadge';
import { Modal } from '../components/common/Modal';
import { corridorService } from '../services/corridorService';
import { useToast } from '../context/ToastContext';
import { CORRIDORS } from '../data/mockData';

export const CorridorAvailability = () => {
  const { addToast } = useToast();
  const [selectedCorridor, setSelectedCorridor] = useState('NDLS-GZB');
  const [selectedDate, setSelectedDate] = useState('2026-09-26');
  const [windows, setWindows] = useState([]);
  const [timetableView, setTimetableView] = useState(null);
  const [selectedWindow, setSelectedWindow] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadCorridorData = async () => {
      setLoading(true);
      try {
        const [winData, ttData] = await Promise.all([
          corridorService.getCorridorWindows({
            corridor: selectedCorridor,
            date: selectedDate
          }),
          corridorService.getTimetableView(selectedCorridor)
        ]);
        setWindows(winData || []);
        setTimetableView(ttData || null);
      } catch (err) {
        console.error('Failed to load timetable data', err);
      } finally {
        setLoading(false);
      }
    };
    loadCorridorData();
  }, [selectedCorridor, selectedDate]);

  const trainPaths = timetableView?.trainPaths || [];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Corridor Availability & Timetable Visualizer"
        subtitle="Railway Working Time Table (WTT)-synchronized slot detection. Visualizes official train occupancy paths and computes safe headway maintenance windows."
        badge="Official WTT No. 64 SSOT"
      />

      {/* Corridor & Date Controls */}
      <div className="p-4 bg-white rounded-lg border border-slate-200 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase mb-1">Select Corridor:</label>
            <select
              value={selectedCorridor}
              onChange={(e) => setSelectedCorridor(e.target.value)}
              className="text-xs p-2 bg-slate-50 border border-slate-300 rounded-md font-semibold text-slate-800 focus:ring-1 focus:ring-rail-700 focus:outline-none"
            >
              {CORRIDORS.map(c => (
                <option key={c.id} value={c.id}>{c.name} ({c.id})</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase mb-1">Target Date:</label>
            <input
              type="date"
              value={selectedDate}
              onChange={(e) => setSelectedDate(e.target.value)}
              className="text-xs p-2 bg-slate-50 border border-slate-300 rounded-md font-medium text-slate-800 focus:ring-1 focus:ring-rail-700 focus:outline-none"
            />
          </div>
        </div>

        {timetableView && (
          <div className="flex flex-wrap items-center gap-3 text-xs bg-slate-50 p-2.5 rounded border border-slate-200">
            <div>
              <span className="text-[10px] font-bold text-slate-400 block uppercase">WTT Source</span>
              <span className="font-semibold text-rail-900">{timetableView.wttReference}</span>
            </div>
            <div className="border-l border-slate-200 pl-3">
              <span className="text-[10px] font-bold text-slate-400 block uppercase">Section Speed</span>
              <span className="font-bold text-slate-800">{timetableView.maxSpeedKmph} km/h</span>
            </div>
            <div className="border-l border-slate-200 pl-3">
              <span className="text-[10px] font-bold text-slate-400 block uppercase">Signalling</span>
              <span className="font-medium text-slate-700">{timetableView.blockSystem}</span>
            </div>
          </div>
        )}
      </div>

      {/* Available Corridor Windows Section */}
      <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6">
        <div className="flex items-center justify-between pb-4 border-b border-slate-200 mb-6">
          <div>
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider font-mono flex items-center gap-2">
              <Clock className="w-4 h-4 text-emerald-600" />
              <span>Safe Headway Maintenance Windows ({windows.length})</span>
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Derived with strict 15-minute headway separation before/after passenger services (Northern Railway WTT No. 64)
            </p>
          </div>
          {windows.length > 0 ? (
            <span className="text-xs px-2.5 py-1 bg-emerald-50 text-emerald-800 rounded font-semibold border border-emerald-200 font-mono">
              {windows.length} Safe Gap(s) Available
            </span>
          ) : (
            <span className="text-xs px-2.5 py-1 bg-amber-50 text-amber-900 rounded font-semibold border border-amber-300 font-mono flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 text-amber-600" />
              <span>DATA_INSUFFICIENT_FOR_SCHEDULING</span>
            </span>
          )}
        </div>

        {loading ? (
          <div className="py-8 text-center text-xs text-slate-500">Evaluating timetable headway gaps...</div>
        ) : windows.length === 0 ? (
          <div className="p-4 bg-amber-50/70 border border-amber-200 rounded-lg text-xs space-y-2">
            <div className="flex items-center gap-2 text-amber-900 font-bold">
              <AlertTriangle className="w-4 h-4 text-amber-600" />
              <span>NO SAFE CONTINUOUS HEADWAY WINDOW DERIVED</span>
            </div>
            <p className="text-amber-800">
              No continuous interval &ge; 2.0 hours with required 15-minute buffers could be computed for corridor <strong>{selectedCorridor}</strong> on {selectedDate}.
              Per Indian Railways safety rules, arbitrary window synthesis is strictly prohibited. Status: <code className="bg-amber-100 px-1.5 py-0.5 rounded font-mono font-bold">DATA_INSUFFICIENT_FOR_SCHEDULING</code>.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {windows.map(win => (
              <div
                key={win.id}
                onClick={() => setSelectedWindow(win)}
                className="p-4 rounded-lg border border-emerald-200 bg-emerald-50/50 hover:bg-emerald-50 hover:border-emerald-400 cursor-pointer transition-all shadow-sm space-y-3"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-bold text-emerald-950 bg-emerald-100/80 px-2 py-0.5 rounded">
                    {win.id}
                  </span>
                  <span className="text-[11px] font-bold text-emerald-700 bg-white px-2 py-0.5 rounded border border-emerald-200">
                    {win.durationHours} hrs
                  </span>
                </div>
                <div>
                  <div className="text-xs font-bold text-slate-800">{win.line}</div>
                  <div className="text-xs text-slate-500 font-mono mt-0.5">{win.startTime} – {win.endTime} IST</div>
                </div>
                <div className="text-[11px] text-slate-600 border-t border-emerald-100 pt-2 flex items-center justify-between">
                  <span>Headway Margin: <strong>15 mins</strong></span>
                  <span className="text-emerald-800 font-semibold flex items-center gap-1">
                    Details <ArrowRight className="w-3 h-3" />
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Official Timetable Train Paths */}
      <div className="bg-white rounded-lg border border-slate-200 shadow-card p-6">
        <div className="flex items-center justify-between pb-4 border-b border-slate-200 mb-4">
          <div>
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider font-mono flex items-center gap-2">
              <Train className="w-4 h-4 text-rail-700" />
              <span>Official Timetable Train Paths ({trainPaths.length})</span>
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Protected train paths in {selectedCorridor} from Working Time Table No. 64
            </p>
          </div>
          <span className="text-xs text-slate-500 font-mono">
            {timetableView?.corridorName || selectedCorridor}
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border border-slate-200 rounded">
            <thead className="bg-slate-50 text-[10px] font-bold uppercase text-slate-600 border-b border-slate-200">
              <tr>
                <th className="p-2.5">Train No & Name</th>
                <th className="p-2.5">Type / Class</th>
                <th className="p-2.5">Assigned Track</th>
                <th className="p-2.5">Departure</th>
                <th className="p-2.5">Section Occupancy</th>
                <th className="p-2.5">Max Speed</th>
                <th className="p-2.5">Priority</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {trainPaths.map((tp, idx) => (
                <tr key={idx} className="hover:bg-slate-50">
                  <td className="p-2.5 font-semibold text-slate-900 font-mono">
                    {tp.trainNo} - {tp.trainName}
                  </td>
                  <td className="p-2.5 text-slate-700">{tp.trainType}</td>
                  <td className="p-2.5 font-medium text-slate-800">{tp.line}</td>
                  <td className="p-2.5 font-mono text-slate-700">{tp.departureTime}</td>
                  <td className="p-2.5 font-mono text-slate-700">
                    {tp.sectionOccupancy?.entryTime} – {tp.sectionOccupancy?.exitTime}
                  </td>
                  <td className="p-2.5 text-slate-700">{tp.speedKmph} km/h</td>
                  <td className="p-2.5">
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      tp.priorityRank === 1 ? 'bg-rose-100 text-rose-800' : (tp.priorityRank === 2 ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-700')
                    }`}>
                      Rank {tp.priorityRank}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Window Detail Modal */}
      {selectedWindow && (
        <Modal
          isOpen={Boolean(selectedWindow)}
          onClose={() => setSelectedWindow(null)}
          title={`Safe Timetable Window: ${selectedWindow.id}`}
          subtitle={`Corridor: ${selectedWindow.corridor} • Track: ${selectedWindow.line}`}
          footer={
            <div className="flex items-center justify-between w-full">
              <span className="text-xs text-slate-500 font-mono">
                Source: Northern Railway WTT No. 64
              </span>
              <button
                onClick={() => setSelectedWindow(null)}
                className="px-3.5 py-1.5 text-xs text-slate-600 hover:bg-slate-100 rounded border border-slate-300"
              >
                Close
              </button>
            </div>
          }
        >
          <div className="space-y-4 text-xs">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Date</div>
                <div className="font-semibold text-slate-800 mt-1">{selectedWindow.date}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Window Hours</div>
                <div className="font-semibold text-slate-800 mt-1">{selectedWindow.startTime} – {selectedWindow.endTime}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Continuous Margin</div>
                <div className="font-semibold text-emerald-700 mt-1 font-mono text-sm">{selectedWindow.durationHours} Hours</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Headway Buffer</div>
                <div className="font-semibold text-slate-800 mt-1">&ge; 15 mins both sides</div>
              </div>
            </div>

            <div className="p-3 bg-emerald-50/70 border border-emerald-200 rounded text-xs space-y-1">
              <div className="font-bold text-emerald-900 flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-emerald-600" />
                <span>Deterministic Safety Verification</span>
              </div>
              <p className="text-emerald-800 text-[11px]">
                This window guarantees that no scheduled passenger train path (Vande Bharat, Rajdhani, Shatabdi) is truncated or delayed, adhering to Railway Board Operating Manual Para 7.15 and G&SR Rule 15.06.
              </p>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
};
