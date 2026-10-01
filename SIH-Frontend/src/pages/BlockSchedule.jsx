import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  CalendarCheck,
  Calendar as CalendarIcon,
  Clock,
  CheckCircle2,
  XCircle,
  UploadCloud,
  Filter,
  Eye,
  Train,
  Check,
  Sparkles,
  Zap,
  RefreshCw,
  Layers,
  AlertCircle,
  AlertTriangle,
  Sun,
  Moon
} from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { StatusBadge } from '../components/common/StatusBadge';
import { DepartmentBadge } from '../components/common/DepartmentBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { Modal } from '../components/common/Modal';
import { ConfirmDialog } from '../components/common/ConfirmDialog';
import { scheduleService } from '../services/scheduleService';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { CORRIDORS } from '../data/mockData';
import { formatDateDisplay } from '../utils/dateTime';

const parseTimeToMinutes = (timeStr) => {
  if (!timeStr) return 0;
  const parts = String(timeStr).split(':').map(Number);
  return (parts[0] || 0) * 60 + (parts[1] || 0);
};

const checkBlockConflict = (blk, allBlocks) => {
  const startA = parseTimeToMinutes(blk.startTime || blk.start_time);
  const endA = parseTimeToMinutes(blk.endTime || blk.end_time);
  return allBlocks.some(other => {
    if (other.id === blk.id) return false;
    if ((other.corridor || '').toUpperCase() !== (blk.corridor || '').toUpperCase()) return false;
    if (other.date !== blk.date) return false;
    const startB = parseTimeToMinutes(other.startTime || other.start_time);
    const endB = parseTimeToMinutes(other.endTime || other.end_time);
    return startA < endB && startB < endA;
  });
};

export const BlockSchedule = () => {
  const navigate = useNavigate();
  const { isPlannerAdmin } = useAuth();
  const { addToast } = useToast();

  const [schedules, setSchedules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState('Timeline'); // 'Timeline' | 'Cards'
  const [corridorFilter, setCorridorFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('ALL');

  const [selectedSchedule, setSelectedSchedule] = useState(null);
  const [publishTarget, setPublishTarget] = useState(null);
  const [explainData, setExplainData] = useState(null);
  const [explainLoading, setExplainLoading] = useState(false);
  const [controllerSignOff, setControllerSignOff] = useState('');

  const loadSchedules = async () => {
    try {
      setLoading(true);
      const data = await scheduleService.getSchedules({
        corridor: corridorFilter,
        status: statusFilter
      });
      setSchedules(data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSchedules();

    const handleDataChanged = () => {
      loadSchedules();
    };

    window.addEventListener('railblock:schedule_approved', handleDataChanged);
    window.addEventListener('railblock:data_changed', handleDataChanged);

    return () => {
      window.removeEventListener('railblock:schedule_approved', handleDataChanged);
      window.removeEventListener('railblock:data_changed', handleDataChanged);
    };
  }, [corridorFilter, statusFilter]);

  const handleAutoGenerate = async () => {
    try {
      setLoading(true);
      const generated = await scheduleService.generateMasterSchedule();
      addToast({
        title: 'Master Schedule Generated',
        message: `Synchronized ${generated.length || 3} corridor maintenance blocks across High Density network.`,
        type: 'success'
      });
      loadSchedules();
    } catch (err) {
      addToast({ title: 'Generation Error', message: err.message, type: 'error' });
    } finally {
      setLoading(false);
    }
  };

  const openScheduleDetails = async (schedule) => {
    setSelectedSchedule(schedule);
    setExplainData(null);
    setExplainLoading(true);
    setControllerSignOff('');
    try {
      const expl = await scheduleService.explainSchedule(schedule.id);
      setExplainData(expl);
    } catch (e) {
      console.warn('Explain schedule failed', e);
    } finally {
      setExplainLoading(false);
    }
  };

  const handleApprove = async (id) => {
    if (explainData && !explainData.canApprove) {
      addToast({
        title: 'Approval Blocked',
        message: 'Open hard conflicts strictly prevent block approval. Resolve all clashes first.',
        type: 'error'
      });
      return;
    }

    if (!controllerSignOff.trim()) {
      addToast({
        title: 'Signature Required',
        message: 'Please enter Controller Name / Staff ID for official HITL authorization.',
        type: 'warning'
      });
      return;
    }

    try {
      await scheduleService.approveSchedule(id);
      addToast({
        title: 'Block Approved',
        message: `Maintenance block ${id} sanctioned by Controller ${controllerSignOff}.`,
        type: 'success'
      });
      loadSchedules();
      setSelectedSchedule(null);
    } catch (err) {
      addToast({ title: 'Approval Failed', message: err.message, type: 'error' });
    }
  };

  const handleReject = async (id) => {
    try {
      await scheduleService.rejectSchedule(id, 'Conflict with high-priority freight paths');
      addToast({
        title: 'Block Rescheduled',
        message: `Block ${id} returned to draft status for adjustment.`,
        type: 'warning'
      });
      loadSchedules();
      setSelectedSchedule(null);
    } catch (err) {
      addToast({ title: 'Action Failed', message: err.message, type: 'error' });
    }
  };

  const handlePublishConfirm = async () => {
    if (!publishTarget) return;
    try {
      await scheduleService.publishSchedule(publishTarget.id);
      addToast({
        title: 'Schedule Dispatched',
        message: `${publishTarget.blockCode} published to live COA and FOIS systems.`,
        type: 'success'
      });
      setPublishTarget(null);
      loadSchedules();
      setSelectedSchedule(null);
    } catch (err) {
      addToast({ title: 'Publish Failed', message: err.message, type: 'error' });
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Master Block Schedule"
        subtitle="Official railway maintenance timetable. Tracks multi-departmental block permits, traffic/power isolation clearance, and synchronization with COA/FOIS train graphs."
        badge="Live Operating Calendar"
        actions={
          <div className="flex items-center gap-2">
            {isPlannerAdmin && (
              <button
                onClick={handleAutoGenerate}
                className="flex items-center gap-1.5 px-3 py-1.5 bg-rail-900 hover:bg-rail-800 text-white rounded-md text-xs font-semibold shadow-sm transition-all"
                title="Generate synchronized master schedule from corridor windows & approved tasks"
              >
                <Sparkles className="w-3.5 h-3.5 text-amber-300" />
                <span>Auto-Generate Master Schedule</span>
              </button>
            )}
            <button
              onClick={loadSchedules}
              className="p-2 text-slate-600 bg-white border border-slate-300 rounded-md hover:bg-slate-50 shadow-sm"
              title="Refresh schedule"
            >
              <RefreshCw className="w-3.5 h-3.5" />
            </button>
            <div className="flex items-center gap-1.5 p-1 bg-white rounded-lg border border-slate-300 shadow-sm text-xs font-semibold">
              {['Timeline', 'Day', 'Week', 'Month'].map((mode) => (
                <button
                  key={mode}
                  onClick={() => setViewMode(mode)}
                  className={`px-3 py-1 rounded transition-colors ${
                    viewMode === mode
                      ? 'bg-rail-900 text-white shadow-sm'
                      : 'text-slate-600 hover:bg-slate-100'
                  }`}
                >
                  {mode}
                </button>
              ))}
            </div>
          </div>
        }
      />

      {/* Filter Bar */}
      <div className="p-3.5 bg-white rounded-lg border border-slate-200 shadow-sm flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex flex-wrap items-center gap-3">
          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase mb-1">Corridor Filter:</label>
            <select
              value={corridorFilter}
              onChange={(e) => setCorridorFilter(e.target.value)}
              className="p-1.5 bg-slate-50 border border-slate-300 rounded font-medium focus:ring-1 focus:ring-rail-700"
            >
              <option value="ALL">All HDN Corridors</option>
              {CORRIDORS.map(c => (
                <option key={c.id} value={c.id}>{c.id} ({c.name.split('(')[0]})</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase mb-1">Status Filter:</label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="p-1.5 bg-slate-50 border border-slate-300 rounded font-medium focus:ring-1 focus:ring-rail-700"
            >
              <option value="ALL">All Statuses</option>
              <option value="Proposed">Proposed / Under Review</option>
              <option value="Draft">Draft</option>
              <option value="Pending Approval">Pending Approval</option>
              <option value="Approved">Approved</option>
              <option value="Published">Published (Dispatched to COA)</option>
            </select>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-slate-500 text-xs">
            Showing <strong className="text-slate-900 font-mono">{schedules.length}</strong> scheduled block windows
          </span>
        </div>
      </div>

      {/* Main Schedule Presentation */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-card p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-200 mb-6 gap-3">
          <div>
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider font-mono flex items-center gap-2">
              <CalendarIcon className="w-4 h-4 text-rail-800" />
              <span>Corridor Maintenance Schedule ({viewMode === 'Timeline' ? '24-Hour Gantt Timeline' : 'Card Matrix'})</span>
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Click any block bar to review permit details, safety isolation, and controller approval
            </p>
          </div>

          <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-lg border border-slate-200 self-start sm:self-auto">
            <button
              type="button"
              onClick={() => setViewMode('Timeline')}
              className={`px-3 py-1 rounded text-xs font-semibold transition-all ${
                viewMode === 'Timeline'
                  ? 'bg-rail-900 text-white shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              24h Gantt Timeline
            </button>
            <button
              type="button"
              onClick={() => setViewMode('Cards')}
              className={`px-3 py-1 rounded text-xs font-semibold transition-all ${
                viewMode === 'Cards'
                  ? 'bg-rail-900 text-white shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Card Matrix
            </button>
          </div>
        </div>

        {schedules.length === 0 ? (
          <div className="py-12 px-6 text-center space-y-4 max-w-lg mx-auto">
            <div className="w-16 h-16 rounded-2xl bg-rail-50 border border-rail-200 text-rail-800 flex items-center justify-center mx-auto shadow-sm">
              <CalendarCheck className="w-8 h-8 text-rail-800" />
            </div>
            <div className="space-y-1">
              <h3 className="text-base font-bold text-slate-900">
                No Master Block Schedules in Database
              </h3>
              <p className="text-xs text-slate-500 leading-relaxed">
                The database is in a clean slate state. Master block schedules compile automatically when departmental requisitions are approved and synchronized into corridor capacity windows.
              </p>
            </div>

            {isPlannerAdmin ? (
              <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-2.5">
                <button
                  type="button"
                  onClick={handleAutoGenerate}
                  className="w-full sm:w-auto px-4 py-2 bg-rail-900 hover:bg-rail-800 text-white rounded-lg text-xs font-bold shadow transition-all flex items-center justify-center gap-1.5"
                >
                  <Sparkles className="w-3.5 h-3.5 text-amber-300" />
                  <span>Auto-Generate Master Schedule</span>
                </button>
                <button
                  type="button"
                  onClick={() => navigate('/optimization')}
                  className="w-full sm:w-auto px-4 py-2 bg-white border border-slate-300 hover:bg-slate-50 text-slate-700 rounded-lg text-xs font-bold transition-all shadow-sm flex items-center justify-center gap-1.5"
                >
                  <span>Run Optimization Engine</span>
                </button>
              </div>
            ) : (
              <p className="text-[11px] text-amber-700 bg-amber-50 p-2.5 rounded-lg border border-amber-200">
                Central Planning has not yet published the integrated corridor timetable for this period.
              </p>
            )}
          </div>
        ) : viewMode === 'Timeline' ? (
          /* 24-HOUR INTERACTIVE GANTT TIMELINE SWIMLANES */
          <div className="space-y-6 overflow-x-auto pb-4">
            {/* 24-Hour Time Scale Header */}
            <div className="min-w-[800px] bg-slate-900 text-white rounded-lg p-3 shadow-sm">
              <div className="grid grid-cols-12 text-[11px] font-mono font-bold text-slate-300 text-center border-b border-slate-700 pb-2">
                <span>00:00</span>
                <span>02:00</span>
                <span>04:00</span>
                <span>06:00</span>
                <span>08:00</span>
                <span>10:00</span>
                <span>12:00</span>
                <span>14:00</span>
                <span>16:00</span>
                <span>18:00</span>
                <span>20:00</span>
                <span>22:00</span>
              </div>
              <div className="flex items-center justify-between text-[10px] text-slate-400 pt-1.5 px-1">
                <span className="flex items-center gap-1"><Moon className="w-3 h-3 text-slate-400" /><span>Night Maintenance Non-Suburban Corridor Windows (01:30 - 04:30)</span></span>
                <span className="flex items-center gap-1"><Sun className="w-3 h-3 text-amber-400" /><span>Daylight High-Speed Traffic Paths</span></span>
              </div>
            </div>

            {/* Corridor Swimlanes */}
            {Array.from(new Set(schedules.map(s => s.corridor || 'NDLS-GZB'))).map(corridorKey => {
              const corridorBlocks = schedules.filter(s => (s.corridor || 'NDLS-GZB') === corridorKey);
              const sampleBlock = corridorBlocks[0] || {};
              return (
                <div key={corridorKey} className="min-w-[800px] border border-slate-200 rounded-lg p-3.5 bg-slate-50/50 space-y-2">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <div className="w-7 h-7 rounded bg-rail-900 text-white font-mono font-bold text-xs flex items-center justify-center">
                        {corridorKey.slice(0, 3)}
                      </div>
                      <div>
                        <span className="font-bold text-xs text-rail-950">{corridorKey}</span>
                        <span className="text-slate-500 text-xs ml-2">({sampleBlock.corridorName || corridorKey})</span>
                      </div>
                    </div>
                    <span className="text-[11px] font-mono text-slate-500">
                      {corridorBlocks.length} Block(s) Scheduled
                    </span>
                  </div>

                  {/* 24-Hour Track Swimlane */}
                  <div className="relative h-16 bg-white border border-slate-300 rounded-lg overflow-hidden shadow-inner flex items-center">
                    {/* Hour Vertical Gridlines */}
                    {Array.from({ length: 12 }).map((_, idx) => (
                      <div
                        key={idx}
                        className="absolute top-0 bottom-0 border-r border-slate-100"
                        style={{ left: `${(idx / 12) * 100}%` }}
                      />
                    ))}

                    {/* Night Window Highlight (01:00 to 05:00 = 4.16% to 20.8%) */}
                    <div
                      className="absolute top-0 bottom-0 bg-emerald-50/60 border-x border-emerald-200/60 pointer-events-none"
                      style={{ left: '4.16%', width: '16.66%' }}
                      title="Standard Night Corridor Gap (01:00 - 05:00)"
                    />

                    {/* Render Corridor Blocks */}
                    {corridorBlocks.map(blk => {
                      const startMin = parseTimeToMinutes(blk.startTime || blk.start_time || '01:30');
                      const endMin = parseTimeToMinutes(blk.endTime || blk.end_time || '04:30');
                      const leftPct = (startMin / 1440) * 100;
                      const widthPct = Math.max(5, ((endMin - startMin) / 1440) * 100);
                      const isConflict = checkBlockConflict(blk, schedules);

                      return (
                        <div
                          key={blk.id}
                          onClick={() => setSelectedSchedule(blk)}
                          style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                          className={`absolute h-12 rounded-md cursor-pointer transition-all p-1.5 flex flex-col justify-between shadow-sm hover:scale-[1.02] hover:z-20 ${
                            isConflict
                              ? 'bg-rose-600 text-white border-2 border-rose-800 animate-pulse ring-2 ring-rose-300'
                              : blk.status === 'Approved' || blk.status === 'Published'
                              ? 'bg-rail-900 text-white border border-rail-950 hover:bg-rail-800'
                              : 'bg-amber-600 text-white border border-amber-700 hover:bg-amber-700'
                          }`}
                        >
                          <div className="flex items-center justify-between gap-1">
                            <span className="font-mono font-bold text-[10px] truncate">{blk.blockCode}</span>
                            {isConflict && (
                              <span className="bg-white text-rose-700 font-extrabold text-[8px] px-1 rounded flex items-center gap-0.5">
                                <AlertTriangle className="w-2.5 h-2.5" />
                                <span>HARD CONFLICT</span>
                              </span>
                            )}
                          </div>
                          <div className="flex items-center justify-between text-[9px] opacity-90">
                            <span>{blk.startTime}-{blk.endTime}</span>
                            <span className="font-bold">{blk.status}</span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          /* CARD MATRIX VIEW */
          <div className="space-y-4">
            {schedules.map((blk) => (
              <div
                key={blk.id}
                onClick={() => setSelectedSchedule(blk)}
                className="p-4 rounded-lg border border-slate-200 hover:border-rail-700 bg-slate-50/60 hover:bg-white shadow-sm hover:shadow-card cursor-pointer transition-all flex flex-col md:flex-row md:items-center justify-between gap-4"
              >
                <div className="flex items-start gap-3.5">
                  <div className="w-10 h-10 rounded-lg bg-rail-900 text-white flex items-center justify-center shrink-0 font-mono font-bold text-xs shadow-sm">
                    {blk.corridor ? blk.corridor.slice(0, 3) : 'IR'}
                  </div>
                  <div>
                    <div className="flex items-center gap-2.5">
                      <span className="font-mono font-bold text-xs text-rail-950 bg-white px-2 py-0.5 rounded border border-slate-200">
                        {blk.blockCode}
                      </span>
                      <span className="font-bold text-xs text-slate-800">{blk.corridorName}</span>
                      <StatusBadge status={blk.status} />
                      {checkBlockConflict(blk, schedules) && (
                        <span className="px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-rose-100 text-rose-800 border border-rose-300 flex items-center gap-1">
                          <AlertTriangle className="w-3 h-3 text-rose-700" />
                          <span>HARD CONFLICT</span>
                        </span>
                      )}
                    </div>

                    <div className="text-xs text-slate-500 mt-1 flex flex-wrap items-center gap-3">
                      <span className="flex items-center gap-1 font-medium text-slate-700">
                        <Clock className="w-3.5 h-3.5 text-slate-400" />
                        <span>{formatDateDisplay(blk.date)} • {blk.startTime} - {blk.endTime} ({blk.durationHours} hrs)</span>
                      </span>
                      <span className="text-slate-300">•</span>
                      <span>Speed Caution: <strong className="text-slate-700">{blk.speedRestrictionKmph || 30} km/h</strong></span>
                    </div>

                    <div className="flex items-center gap-1.5 mt-2">
                      {(blk.departments || []).map(d => (
                        <DepartmentBadge key={d} department={d} showIcon={false} />
                      ))}
                      <span className="text-[11px] text-slate-500 font-mono font-semibold ml-2">
                        {blk.tasksCount || 1} Tasks Bundled
                      </span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between md:justify-end gap-3 pt-3 md:pt-0 border-t md:border-t-0 border-slate-200 text-xs">
                  <div className="text-right hidden sm:block">
                    <div className="text-[10px] text-slate-400 uppercase font-semibold">Efficiency Gain</div>
                    <div className="font-mono font-bold text-emerald-700 text-sm">+{blk.efficiencyGainPercent || 35}%</div>
                  </div>

                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setSelectedSchedule(blk);
                    }}
                    className="px-3.5 py-1.5 bg-rail-900 text-white rounded text-xs font-semibold hover:bg-rail-800 transition-colors shadow-sm"
                  >
                    Manage Block
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Schedule Detail & Approval Drawer / Modal */}
      {selectedSchedule && (
        <Modal
          isOpen={Boolean(selectedSchedule)}
          onClose={() => setSelectedSchedule(null)}
          title={`Block Specification: ${selectedSchedule.blockCode}`}
          subtitle={`${selectedSchedule.corridorName} • Scheduled: ${formatDateDisplay(selectedSchedule.date)}`}
          footer={
            <div className="flex items-center justify-between w-full">
              <span className="text-xs text-slate-500">
                {selectedSchedule.controllerApproval}
              </span>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => setSelectedSchedule(null)}
                  className="px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-100 rounded border border-slate-300"
                >
                  Close
                </button>

                {isPlannerAdmin && (
                  <>
                    {selectedSchedule.status !== 'Approved' && selectedSchedule.status !== 'Published' && (
                      <button
                        onClick={() => handleApprove(selectedSchedule.id)}
                        disabled={Boolean(explainData && !explainData.canApprove)}
                        className={`px-3 py-1.5 text-xs font-semibold rounded shadow-sm transition-all ${
                          explainData && !explainData.canApprove
                            ? 'bg-slate-300 text-slate-500 cursor-not-allowed border border-slate-300'
                            : 'text-white bg-emerald-700 hover:bg-emerald-800'
                        }`}
                        title={explainData && !explainData.canApprove ? 'Blocked: Hard conflicts present' : 'Sanction Block'}
                      >
                        {explainData && !explainData.canApprove ? 'Sanction Blocked' : 'Approve Block (HITL)'}
                      </button>
                    )}
                    {selectedSchedule.status === 'Approved' && (
                      <button
                        onClick={() => setPublishTarget(selectedSchedule)}
                        className="px-3.5 py-1.5 text-xs font-semibold text-white bg-rail-900 hover:bg-rail-800 rounded shadow-sm flex items-center gap-1.5"
                      >
                        <UploadCloud className="w-3.5 h-3.5" />
                        <span>Publish to COA</span>
                      </button>
                    )}
                  </>
                )}
              </div>
            </div>
          }
        >
          <div className="space-y-4 text-xs">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Date</div>
                <div className="font-semibold text-slate-800 mt-1">{formatDateDisplay(selectedSchedule.date)}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Allocated Time</div>
                <div className="font-semibold text-slate-800 mt-1">{selectedSchedule.startTime} - {selectedSchedule.endTime}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Duration</div>
                <div className="font-semibold text-emerald-700 mt-1 font-mono">{selectedSchedule.durationHours} Hours</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Status</div>
                <div className="mt-1"><StatusBadge status={selectedSchedule.status} /></div>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3 p-3 bg-slate-50 rounded border border-slate-200">
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Traffic Block Status</div>
                <div className="font-bold text-slate-800 mt-0.5">
                  {selectedSchedule.trafficBlockGranted ? 'Granted by Chief Operating Controller' : 'Pending Formal Traffic Permit'}
                </div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">25kV Power Block Status</div>
                <div className="font-bold text-slate-800 mt-0.5">
                  {selectedSchedule.powerBlockGranted ? 'Power Isolation Permit Approved' : 'No Traction Isolation Required'}
                </div>
              </div>
            </div>

            {/* Explainable AI Decision Transparency ("Why this Window?") */}
            <div className="p-3.5 bg-blue-50/60 rounded-lg border border-blue-200 space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-bold text-blue-900 text-xs flex items-center gap-1.5 font-mono">
                  <Sparkles className="w-4 h-4 text-blue-600" />
                  <span>Why this Window? (WTT & Railway Rule Alignment)</span>
                </span>
                {explainLoading && <span className="text-[10px] text-blue-600">Loading audit trail...</span>}
              </div>

              {explainData && (
                <div className="space-y-2 text-[11px]">
                  <p className="text-slate-800 leading-relaxed font-medium">
                    {explainData.whyThisWindow}
                  </p>

                  {/* Protected Passenger Trains */}
                  <div className="bg-white p-2.5 rounded border border-blue-100">
                    <span className="text-[10px] font-bold uppercase text-slate-500 block mb-1">
                      Protected Timetable Train Paths (&ge;15m Headway Buffer):
                    </span>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-1.5 font-mono">
                      {explainData.trainsProtected?.map((t, idx) => (
                        <div key={idx} className="flex items-center justify-between text-[10px] p-1 bg-slate-50 rounded">
                          <span className="font-semibold text-slate-800">{t.trainNo} {t.trainName}</span>
                          <span className="text-emerald-700 font-bold px-1.5 py-0.2 bg-emerald-50 rounded border border-emerald-200">
                            {t.status} (+{t.headwayBufferMinutes}m)
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Verified Regulatory Rules */}
                  <div className="bg-white p-2 rounded border border-blue-100">
                    <span className="text-[10px] font-bold uppercase text-slate-500 block mb-1">
                      Verified Regulatory Standards:
                    </span>
                    <div className="flex flex-wrap gap-1">
                      {explainData.rulesChecked?.map((r, idx) => (
                        <span key={idx} className="px-1.5 py-0.5 rounded bg-blue-100/70 text-blue-900 text-[10px] font-medium" title={r.summary}>
                          {r.rule}
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Open Conflict Warning Banner */}
                  {explainData.openConflictsCount > 0 ? (
                    <div className="p-2.5 bg-rose-100 border border-rose-300 rounded text-rose-900 font-bold flex items-center gap-2">
                      <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
                      <span>HARD CONFLICT DETECTED ({explainData.openConflictsCount}): Block sanction strictly blocked under G&SR Rule 15.06 until clash is resolved.</span>
                    </div>
                  ) : (
                    <div className="p-2 bg-emerald-50 border border-emerald-200 rounded text-emerald-800 flex items-center gap-1.5">
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                      <span>Zero open hard conflicts. Timetable separation certified.</span>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* HITL Controller Digital Signature Requirement */}
            {isPlannerAdmin && selectedSchedule.status !== 'Approved' && (
              <div className="p-3 bg-amber-50/70 border border-amber-200 rounded-lg space-y-2">
                <span className="font-bold text-amber-950 text-xs block">
                  Mandatory Human-in-the-Loop (HITL) Controller Sign-Off:
                </span>
                <p className="text-[11px] text-amber-800">
                  Per Railway Board Operating Manual, autonomous approval is prohibited. Enter designated Section Controller Name / Staff PIN to grant block.
                </p>
                <input
                  type="text"
                  placeholder="e.g. SC-R.Sharma (Sr. DOM / Section Controller)"
                  value={controllerSignOff}
                  onChange={(e) => setControllerSignOff(e.target.value)}
                  className="w-full text-xs p-2 bg-white border border-amber-300 rounded font-medium text-slate-900 focus:outline-none focus:ring-1 focus:ring-amber-500"
                />
              </div>
            )}

            <div>
              <div className="text-[10px] text-slate-400 uppercase font-semibold mb-1.5">Bundled Maintenance Work Orders ({selectedSchedule.taskIds?.length || 0})</div>
              <div className="space-y-1.5">
                {(selectedSchedule.taskIds || []).map(tId => (
                  <div key={tId} className="p-2.5 bg-slate-100 rounded border border-slate-200 flex items-center justify-between font-mono">
                    <span className="font-bold text-rail-900">{tId}</span>
                    <span className="text-[11px] text-slate-600">Synchronized Joint Permit</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </Modal>
      )}

      {/* Publish Confirmation Dialog */}
      <ConfirmDialog
        isOpen={Boolean(publishTarget)}
        onClose={() => setPublishTarget(null)}
        onConfirm={handlePublishConfirm}
        title="Publish Maintenance Block to COA / FOIS"
        message={`Are you sure you want to publish ${publishTarget?.blockCode} on corridor ${publishTarget?.corridorName}? This will broadcast the maintenance block to all active railway traffic controllers and crew booking systems.`}
        confirmText="Publish to Live Systems"
      />
    </div>
  );
};
