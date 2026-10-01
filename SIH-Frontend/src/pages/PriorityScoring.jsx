import React, { useState, useEffect } from 'react';
import { ListOrdered, AlertCircle, Award, ArrowDown, HelpCircle, Filter } from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { DataTable } from '../components/common/DataTable';
import { DepartmentBadge } from '../components/common/DepartmentBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { StatusBadge } from '../components/common/StatusBadge';
import { priorityService } from '../services/priorityService';
import { LoadingSkeleton } from '../components/common/LoadingSkeleton';

export const PriorityScoring = () => {
  const [rankedTasks, setRankedTasks] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadRanking = async () => {
      setLoading(true);
      try {
        const data = await priorityService.getPriorityScores();
        setRankedTasks(data);
      } finally {
        setLoading(false);
      }
    };
    loadRanking();
  }, []);

  const top3 = rankedTasks.slice(0, 3);

  const columns = [
    {
      header: 'Rank',
      key: 'rank',
      sortable: true,
      className: 'w-16 font-mono font-bold text-slate-800 text-center',
      render: (val) => {
        if (val === 1) return <span className="px-2 py-0.5 rounded bg-rose-600 text-white font-bold">#1</span>;
        if (val === 2) return <span className="px-2 py-0.5 rounded bg-amber-500 text-white font-bold">#2</span>;
        if (val === 3) return <span className="px-2 py-0.5 rounded bg-blue-600 text-white font-bold">#3</span>;
        return <span className="text-slate-500 font-mono font-bold">#{val}</span>;
      }
    },
    {
      header: 'Task ID',
      key: 'id',
      sortable: true,
      className: 'w-28 font-mono font-bold text-rail-900',
      render: (val) => val
    },
    {
      header: 'Department',
      key: 'department',
      sortable: true,
      render: (val) => <DepartmentBadge department={val} showIcon={false} />
    },
    {
      header: 'Defect & Location',
      key: 'defectType',
      render: (_, row) => (
        <div>
          <div className="font-semibold text-slate-900 line-clamp-1">{row.defectType}</div>
          <div className="text-[11px] text-slate-500 line-clamp-1">{row.location} ({row.corridor})</div>
        </div>
      )
    },
    {
      header: 'Severity',
      key: 'severity',
      sortable: true,
      render: (val) => <PriorityBadge severity={val} />
    },
    {
      header: 'Overdue Days',
      key: 'overdueDays',
      sortable: true,
      className: 'text-center font-mono font-semibold',
      render: (val) => `${val} days`
    },
    {
      header: 'Overdue Days',
      key: 'overdueDays',
      sortable: true,
      className: 'text-center font-mono font-semibold',
      render: (val) => `${val || 0} days`
    },
    {
      header: 'Priority Band',
      key: 'priorityBand',
      sortable: true,
      className: 'text-center font-mono font-bold text-slate-700',
      render: (val, row) => {
        const band = val || (row.priorityScore >= 80 ? 'P1_CRITICAL' : row.priorityScore >= 60 ? 'P2_HIGH' : row.priorityScore >= 40 ? 'P3_MEDIUM' : 'P4_LOW');
        const color = band.includes('P1') ? 'bg-rose-100 text-rose-800 border-rose-200' : band.includes('P2') ? 'bg-amber-100 text-amber-800 border-amber-200' : band.includes('P3') ? 'bg-blue-100 text-blue-800 border-blue-200' : 'bg-slate-100 text-slate-700 border-slate-200';
        return <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold border ${color}`}>{band}</span>;
      }
    },
    {
      header: 'System Priority',
      key: 'priorityScore',
      sortable: true,
      className: 'w-32 text-center',
      render: (val) => (
        <div className="flex items-center justify-center gap-1.5">
          <div className="px-2.5 py-1 rounded bg-slate-900 text-white flex items-center justify-center font-mono font-bold text-xs shadow-sm">
            {val}/100
          </div>
        </div>
      )
    },
    {
      header: 'Status',
      key: 'status',
      sortable: true,
      render: (val) => <StatusBadge status={val} />
    }
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Priority Scoring & Ranking Engine"
        subtitle="Authoritative CSP maintenance urgency ordering calculated deterministically from operational facts: Subtype Base Criticality (10-40), Defect Severity (5-30), Traffic Impact (0-20), Asset Condition (2-15), Overdue Backlog (0-20), and HDN Corridor Density (0-5), with an Emergency Floor of 95."
        badge="Authoritative Engine v3.0 (Deterministic)"
      />

      {/* Top 3 Visual Podium Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {top3.map((task, idx) => {
          const colors = [
            { border: 'border-rose-400 bg-rose-50/40', badge: 'bg-rose-600', text: 'text-rose-700' },
            { border: 'border-amber-400 bg-amber-50/40', badge: 'bg-amber-600', text: 'text-amber-700' },
            { border: 'border-blue-400 bg-blue-50/40', badge: 'bg-blue-600', text: 'text-blue-700' }
          ][idx];

          const band = task.priorityBand || (task.priorityScore >= 80 ? 'P1_CRITICAL' : task.priorityScore >= 60 ? 'P2_HIGH' : 'P3_MEDIUM');

          return (
            <div
              key={task.id}
              className={`p-4 rounded-lg bg-white border-2 shadow-card flex flex-col justify-between ${colors.border}`}
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className={`px-2.5 py-0.5 rounded text-white font-mono font-extrabold text-xs ${colors.badge}`}>
                      RANK #{task.rank}
                    </span>
                    <span className="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200">
                      {band}
                    </span>
                  </div>
                  <div className="text-right">
                    <span className="text-[10px] uppercase font-bold text-slate-400">Score</span>
                    <div className="text-xl font-extrabold font-mono text-slate-900 leading-none">
                      {task.priorityScore}<span className="text-xs font-normal text-slate-400">/100</span>
                    </div>
                  </div>
                </div>

                <div className="font-mono font-bold text-xs text-rail-900 mb-1">{task.id}</div>
                <div className="text-xs font-bold text-slate-800 line-clamp-1">{task.defectType}</div>
                <p className="text-[11px] text-slate-500 mt-1 line-clamp-2 leading-relaxed">
                  {task.description}
                </p>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-200/80 text-xs">
                <div className="flex items-center justify-between text-[11px] mb-1">
                  <span className="text-slate-500">Department:</span>
                  <span className="font-semibold text-slate-800">{task.department}</span>
                </div>
                <div className="flex items-center justify-between text-[11px]">
                  <span className="text-slate-500">Corridor / Severity:</span>
                  <span className="font-mono font-bold text-slate-800">{task.corridor} • {task.severity}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Formula Explanation Banner */}
      <div className="p-4 bg-slate-900 text-white rounded-lg border border-slate-800 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded bg-rail-800 text-amber-300">
            <Award className="w-5 h-5" />
          </div>
          <div>
            <div className="font-bold text-ir-saffron uppercase tracking-wider text-[11px]">
              Authoritative System Priority Engine (v3.0)
            </div>
            <div className="text-slate-300 text-xs mt-0.5">
              Strictly derived by CSP Priority Engine from operational characteristics. Requester manual override is prohibited.
            </div>
          </div>
        </div>
        <div className="px-3 py-1.5 rounded bg-rail-950 border border-rail-800 font-mono text-amber-300 font-bold text-xs shrink-0">
          Deterministic 0-100 Order
        </div>
      </div>

      {/* Full Priority Table */}
      <DataTable
        columns={columns}
        data={rankedTasks}
        loading={loading}
        pageSize={10}
        searchKeys={['id', 'defectType', 'location', 'department', 'corridor']}
        searchPlaceholder="Search priority table..."
      />
    </div>
  );
};
