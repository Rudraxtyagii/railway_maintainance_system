import React, { useState, useEffect } from 'react';
import { Plus, Filter, Eye, Edit3, Trash2, CheckCircle, Search, RefreshCw, Train, Shield, ArrowRight } from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { DataTable } from '../components/common/DataTable';
import { StatusBadge } from '../components/common/StatusBadge';
import { DepartmentBadge } from '../components/common/DepartmentBadge';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { Modal } from '../components/common/Modal';
import { ConfirmDialog } from '../components/common/ConfirmDialog';
import { taskService } from '../services/taskService';
import { corridorService } from '../services/corridorService';
import { useToast } from '../context/ToastContext';
import { useAuth } from '../context/AuthContext';
import { CORRIDORS, DEPARTMENTS } from '../data/mockData';

import { MaintenanceTypeModal } from '../components/common/MaintenanceTypeModal';
import { formatDateDisplay, getTodayDateString } from '../utils/dateTime';
import { priorityService } from '../services/priorityService';

export const BlockRequests = () => {
  const { isPlannerAdmin, userDepartment, user } = useAuth();
  const { addToast } = useToast();

  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [corridors, setCorridors] = useState([]);

  // Filters
  const [departmentFilter, setDepartmentFilter] = useState('ALL');
  const [corridorFilter, setCorridorFilter] = useState('ALL');
  const [severityFilter, setSeverityFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('ALL');

  // Modals
  const [selectedTask, setSelectedTask] = useState(null);
  const [isEditOpen, setIsEditOpen] = useState(false);
  const [isTaxonomyOpen, setIsTaxonomyOpen] = useState(false);
  const [taskToEdit, setTaskToEdit] = useState(null);
  const [taskToDelete, setTaskToDelete] = useState(null);

  // Location Hierarchy State
  const [hierarchy, setHierarchy] = useState({});

  // Form State (Operational Facts Only - No Priority Selector)
  const initialForm = {
    department: DEPARTMENTS.ENGINEERING,
    maintenanceType: 'TRACK',
    maintenanceSubtype: 'BCM_DEEP_SCREENING',
    defectType: 'Ballast Cleaning Machine (BCM) Deep Screening',
    description: 'Track geometry restoration and ballast deep screening.',
    zone: 'NR',
    division: 'Delhi',
    corridor: 'NDLS-GZB',
    section: 'NDLS-GZB',
    station: 'NDLS',
    trackAsset: 'UP Main Line',
    location: 'NR/Delhi/NDLS-GZB - NDLS-GZB (NDLS) [UP Main Line]',
    assetCondition: 'CRITICAL',
    severity: 'High',
    trafficImpactStatus: 'Line Closed',
    durationHours: 4.0,
    preferredDate: getTodayDateString(),
    preferredWindow: '01:30 - 04:30',
    overdueDays: 7,
    requiresTrafficBlock: true,
    requiresPowerBlock: false,
    speedRestrictionKmph: 20,
    notes: ''
  };
  const [formData, setFormData] = useState(initialForm);


  const loadData = async () => {
    try {
      setLoading(true);
      const [fetchedTasks, fetchedCorridors] = await Promise.all([
        taskService.getTasks({
          department: departmentFilter,
          corridor: corridorFilter,
          severity: severityFilter,
          status: statusFilter
        }),
        corridorService.getCorridors()
      ]);
      setTasks(fetchedTasks);
      setCorridors(fetchedCorridors);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();

    const handleDataChanged = () => {
      loadData();
    };

    window.addEventListener('railblock:task_created', handleDataChanged);
    window.addEventListener('railblock:task_updated', handleDataChanged);
    window.addEventListener('railblock:hitl_decision', handleDataChanged);
    window.addEventListener('railblock:database_reset', handleDataChanged);
    window.addEventListener('railblock:data_changed', handleDataChanged);

    return () => {
      window.removeEventListener('railblock:task_created', handleDataChanged);
      window.removeEventListener('railblock:task_updated', handleDataChanged);
      window.removeEventListener('railblock:hitl_decision', handleDataChanged);
      window.removeEventListener('railblock:database_reset', handleDataChanged);
      window.removeEventListener('railblock:data_changed', handleDataChanged);
    };
  }, [departmentFilter, corridorFilter, severityFilter, statusFilter]);

  // Load authoritative location hierarchy
  useEffect(() => {
    const fetchHierarchy = async () => {
      try {
        const data = await corridorService.getLocationHierarchy();
        if (data && Object.keys(data).length > 0) {
          setHierarchy(data);
        }
      } catch (err) {
        console.error('Failed to load hierarchy:', err);
      }
    };
    fetchHierarchy();
  }, []);

  const [highlightTaskId, setHighlightTaskId] = useState(null);

  const handleCreateSubmit = async (e) => {
    e.preventDefault();
    if (!formData.description || !formData.location) {
      addToast({ title: 'Validation Error', message: 'Description and Location are mandatory fields.', type: 'warning' });
      return;
    }

    try {
      // Send purely operational facts to the backend - Priority is strictly derived by the system
      const payload = {
        department: formData.department,
        maintenanceType: formData.maintenanceType,
        maintenanceSubtype: formData.maintenanceSubtype,
        defectType: formData.defectType,
        description: formData.description,
        location: formData.location,
        corridor: formData.corridor,
        divisionId: formData.division || 'DLI',
        sectionName: formData.section || formData.corridor,
        lineType: formData.trackAsset || 'UP Main Line',
        stationFrom: formData.station || 'NDLS',
        stationTo: formData.corridor ? formData.corridor.split('-')[1] || 'GZB' : 'GZB',
        severity: formData.severity || 'High',
        assetCondition: formData.assetCondition || 'PREVENTIVE',
        durationHours: formData.durationHours,
        preferredDate: formData.preferredDate,
        requestedDate: formData.preferredDate,
        preferredWindow: formData.preferredWindow,
        overdueDays: formData.overdueDays || 0,
        requiresTrafficBlock: formData.requiresTrafficBlock,
        requiresPowerBlock: formData.requiresPowerBlock,
        speedRestrictionKmph: formData.speedRestrictionKmph,
        trafficImpactStatus: formData.trafficImpactStatus || (formData.requiresTrafficBlock ? 'Line Closed' : 'Zero Delay'),
        notes: formData.notes
      };

      const created = await taskService.createTask(payload);
      addToast({
        title: 'Block Request Submitted',
        message: 'Request submitted successfully. Status: Pending Review.',
        type: 'success'
      });
      setFormData(initialForm);


      // Auto-reset filters so new task is 100% visible
      setDepartmentFilter('ALL');
      setCorridorFilter('ALL');
      setSeverityFilter('ALL');
      setStatusFilter('ALL');

      setHighlightTaskId(created.id);
      setTasks(prev => [created, ...prev.filter(t => t.id !== created.id)]);

      setTimeout(() => {
        loadData();
      }, 400);
    } catch (err) {
      addToast({ title: 'Submission Failed', message: err.message, type: 'error' });
    }
  };

  const handleEditSubmit = async (e) => {
    e.preventDefault();
    try {
      const updated = await taskService.updateTask(taskToEdit.id, taskToEdit);
      addToast({
        title: 'Request Updated',
        message: `Changes to ${taskToEdit.id} have been saved.`,
        type: 'success'
      });
      setIsEditOpen(false);
      setTaskToEdit(null);
      setTasks(prev => prev.map(t => t.id === updated.id ? updated : t));
      loadData();
    } catch (err) {
      addToast({ title: 'Update Failed', message: err.message, type: 'error' });
    }
  };

  const handleDeleteConfirm = async () => {
    if (!taskToDelete) return;
    try {
      await taskService.deleteTask(taskToDelete.id);
      addToast({
        title: 'Request Removed',
        message: `Block request ${taskToDelete.id} was deleted.`,
        type: 'info'
      });
      setTasks(prev => prev.filter(t => t.id !== taskToDelete.id));
      setTaskToDelete(null);
      loadData();
    } catch (err) {
      addToast({ title: 'Delete Failed', message: err.message, type: 'error' });
    }
  };

  const columns = [
    {
      header: 'Request ID',
      key: 'id',
      sortable: true,
      className: 'w-36 font-mono font-bold text-rail-900',
      render: (val) => (
        <div className="flex items-center gap-1.5">
          <span>{val}</span>
          {highlightTaskId === val && (
            <span className="px-1.5 py-0.5 rounded text-[9px] font-mono font-bold bg-emerald-600 text-white animate-pulse shadow-sm">
              NEW
            </span>
          )}
        </div>
      )
    },
    {
      header: 'Department',
      key: 'department',
      sortable: true,
      render: (val) => <DepartmentBadge department={val || 'Engineering'} showIcon={false} />
    },
    {
      header: 'Corridor',
      key: 'corridor',
      sortable: true,
      render: (val) => <span className="font-semibold text-slate-800">{val || 'NDLS-GZB'}</span>
    },
    {
      header: 'Defect / Location',
      key: 'defectType',
      render: (_, row) => (
        <div>
          <div className="font-semibold text-slate-800 line-clamp-1">{row.defectType || 'Track Maintenance'}</div>
          <div className="text-[11px] text-slate-500 line-clamp-1">{row.location || 'Section Track Km'}</div>
        </div>
      )
    },
    {
      header: 'Defect Severity',
      key: 'severity',
      sortable: true,
      render: (val) => (
        <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded text-xs font-semibold ${
          (val || '').toLowerCase() === 'critical' ? 'bg-rose-100 text-rose-800 border border-rose-300' :
          (val || '').toLowerCase() === 'high' ? 'bg-amber-100 text-amber-800 border border-amber-300' :
          (val || '').toLowerCase() === 'medium' ? 'bg-blue-100 text-blue-800 border border-blue-300' :
          'bg-slate-100 text-slate-700 border border-slate-300'
        }`}>
          {val || 'Medium'}
        </span>
      )
    },
    ...(isPlannerAdmin ? [{
      header: 'System Priority',
      key: 'priorityScore',
      sortable: true,
      className: 'text-center',
      render: (val, row) => (
        <div className="flex items-center justify-center gap-1.5">
          <span className="font-mono font-bold text-xs px-2 py-0.5 rounded bg-slate-900 text-white shadow-xs">
            {val !== undefined && val !== null ? `${val}/100` : 'N/A'}
          </span>
          <span className={`px-1.5 py-0.2 rounded text-[10px] font-bold ${
            row.priorityBand === 'CRITICAL' ? 'bg-rose-600 text-white' :
            row.priorityBand === 'HIGH' ? 'bg-amber-600 text-white' :
            row.priorityBand === 'MEDIUM' ? 'bg-blue-600 text-white' : 'bg-slate-600 text-white'
          }`}>
            {row.priorityBand || (val >= 85 ? 'CRITICAL' : val >= 70 ? 'HIGH' : val >= 45 ? 'MEDIUM' : 'LOW')}
          </span>
        </div>
      )
    }] : []),
    {
      header: 'Requested Window',
      key: 'preferredWindow',
      render: (_, row) => (
        <div>
          <div className="font-medium text-slate-700 flex items-center gap-1.5">
            <span>{formatDateDisplay(row.requestedDate || row.preferredDate)}</span>
            {row.hasConflicts && (
              <span className="px-1.5 py-0.2 rounded text-[9px] font-mono font-bold bg-rose-100 text-rose-800 border border-rose-300">
                ⚠ CONFLICT
              </span>
            )}
          </div>
          <div className="text-[11px] text-slate-500">{row.preferredWindow || '01:30 - 04:30'} ({row.durationHours || 2.5}h)</div>
        </div>
      )
    },
    {
      header: 'HITL Status',
      key: 'hitlStatus',
      sortable: true,
      render: (val) => (
        <span className={`px-2 py-0.5 rounded-full text-[10px] font-mono font-bold ${
          val === 'CONTROLLER_APPROVED' ? 'bg-emerald-100 text-emerald-800 border border-emerald-200' :
          val === 'CONTROLLER_MODIFIED' ? 'bg-indigo-100 text-indigo-800 border border-indigo-200' :
          val === 'CONTROLLER_DENIED' ? 'bg-red-100 text-red-800 border border-red-200' :
          val === 'EMERGENCY_OVERRIDE_APPROVED' ? 'bg-amber-100 text-amber-800 border border-amber-200' : 'bg-slate-100 text-slate-700'
        }`}>
          {val || 'PENDING_REVIEW'}
        </span>
      )
    },
    {
      header: 'Status',
      key: 'status',
      sortable: true,
      render: (val) => <StatusBadge status={val} />
    },
    {
      header: 'Actions',
      key: 'actions',
      className: 'w-28 text-right',
      render: (_, row) => (
        <div className="flex items-center justify-end gap-1.5" onClick={(e) => e.stopPropagation()}>
          <button
            onClick={() => setSelectedTask(row)}
            className="p-1 text-slate-500 hover:text-rail-800 hover:bg-slate-100 rounded"
            title="View Details"
          >
            <Eye className="w-3.5 h-3.5" />
          </button>
          <button
            onClick={() => {
              setTaskToEdit({ ...row });
              setIsEditOpen(true);
            }}
            className="p-1 text-slate-500 hover:text-amber-700 hover:bg-slate-100 rounded"
            title="Edit Request"
          >
            <Edit3 className="w-3.5 h-3.5" />
          </button>
          {isPlannerAdmin && (
            <button
              onClick={() => setTaskToDelete(row)}
              className="p-1 text-slate-500 hover:text-rose-700 hover:bg-slate-100 rounded"
              title="Delete Request"
            >
              <Trash2 className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      )
    }
  ];

  const handleIngestLiveStreamSample = async () => {
    try {
      const depts = [
        {
          divisionId: 'DLI',
          sectionName: 'NDLS-GZB',
          lineType: 'UP Main',
          stationFrom: 'NDLS',
          stationTo: 'GZB',
          nominatedDate: '2026-09-18',
          plannedStartTime: '01:30',
          plannedEndTime: '04:30',
          demandedTime: '3.0 hrs',
          requestingDept: 'Engineering',
          blockPurpose: 'Mechanized Track Deep Screening & Packing',
          description: 'BCM Machine deployment Section Km 22/0 to 24/0',
          trafficImpactStatus: 'Zero Passenger Delay / Night Corridor',
          corridor: 'NDLS-GZB',
          location: 'Section Km 22/0',
          severity: 'Critical',
          overdueDays: 5,
          requiresPowerBlock: true,
          requiresTrafficBlock: true,
          speedRestrictionKmph: 25
        },
        {
          divisionId: 'DLI',
          sectionName: 'NDLS-GZB',
          lineType: 'UP Slow',
          stationFrom: 'ANVR',
          stationTo: 'SBB',
          nominatedDate: '2026-09-18',
          plannedStartTime: '02:00',
          plannedEndTime: '04:00',
          demandedTime: '2.0 hrs',
          requestingDept: 'Traction Distribution',
          blockPurpose: '25kV OHE Contact Wire Inspection',
          description: 'OHE bracket alignment & dropper inspection',
          trafficImpactStatus: 'Zero Delay',
          corridor: 'NDLS-GZB',
          location: 'Section Km 23/2',
          severity: 'High',
          overdueDays: 2,
          requiresPowerBlock: true,
          requiresTrafficBlock: false,
          speedRestrictionKmph: 30
        }
      ];

      const { ingestService } = await import('../services/ingestService');
      const res = await ingestService.ingestStreamBatch(depts, 'COA_LIVE_FEED');
      addToast({
        title: 'Real-Time Stream Ingested',
        message: `Successfully ingested ${res.recordsIngested} COA records into PostgreSQL! Stream ID: ${res.streamId}`,
        type: 'success'
      });
      loadData();
    } catch (err) {
      addToast({ title: 'Stream Ingestion Error', message: err.message, type: 'error' });
    }
  };

  const departmentTasks = isPlannerAdmin
    ? tasks
    : tasks.filter(t => !userDepartment || t.department === userDepartment || (t.department && userDepartment && t.department.toLowerCase().includes(userDepartment.toLowerCase())));

  return (
    <div className="space-y-6">
      <PageHeader
        title={isPlannerAdmin ? "Central Block Requests Backlog" : `${user?.department || 'Departmental'} Block Requisitions`}
        subtitle={
          isPlannerAdmin
            ? "Unified register of maintenance demands across Engineering, S&T, and Traction Distribution. Senior DOM review and sanction authority active."
            : "Submit railway maintenance traffic and power block demands to Central Planning (Sr. DOM) and track live sanction status."
        }
        badge={isPlannerAdmin ? "Central Planning Governance" : `${user?.department || 'Department'} Requisition Portal`}
        actions={
          <div className="flex items-center gap-2">
            {isPlannerAdmin ? (
              <>
                <button
                  onClick={handleIngestLiveStreamSample}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-amber-600 hover:bg-amber-700 text-white rounded-md text-xs font-semibold shadow-sm transition-all"
                  title="Ingest live CRIS COA 3-tier telemetry stream batch"
                >
                  <Train className="w-3.5 h-3.5" />
                  <span>📡 Ingest Live COA Stream</span>
                </button>
                <a
                  href="/hitl-review"
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-900 hover:bg-slate-800 text-amber-300 border border-slate-700 rounded-md text-xs font-semibold shadow-sm transition-all"
                  title="Admin/DOM reviews and approves departmental requisitions"
                >
                  <Shield className="w-3.5 h-3.5 text-amber-400" />
                  <span>HITL Approval Queue</span>
                  <ArrowRight className="w-3 h-3 text-slate-400" />
                </a>
              </>
            ) : null}
            <button
              onClick={loadData}
              className="p-2 text-slate-600 bg-white border border-slate-300 rounded-md hover:bg-slate-50 shadow-sm"
              title="Refresh register"
            >
              <RefreshCw className="w-3.5 h-3.5" />
            </button>
          </div>
        }
      />

      {/* Role Notice Banner for Admin */}
      {isPlannerAdmin && (
        <div className="p-3 bg-gradient-to-r from-slate-900 to-rail-950 text-white rounded-lg border border-slate-800 shadow-sm flex items-center justify-between gap-3 text-xs">
          <div className="flex items-center gap-2.5">
            <div className="w-7 h-7 rounded-full bg-amber-500/20 text-amber-300 flex items-center justify-center font-bold">
              <Shield className="w-4 h-4" />
            </div>
            <div>
              <span className="font-bold text-amber-300">Admin Governance Mode (Sr. DOM / Central Planning):</span>
              <span className="text-slate-300 ml-1.5">
                You have review and sanctioning authority. In accordance with IR protocol, requisitions are submitted by Departmental Officers (Engineering, S&T, TRD).
              </span>
            </div>
          </div>
          <a
            href="/hitl-review"
            className="px-2.5 py-1 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold rounded text-[11px] shrink-0 transition-colors"
          >
            Review Pending Blocks →
          </a>
        </div>
      )}

      {/* Direct Requisition Form Card for Department Officers */}
      {!isPlannerAdmin && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-card p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-rail-900 text-white flex items-center justify-center font-bold">
                <Plus className="w-4 h-4 text-ir-saffron" />
              </div>
              <div>
                <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider font-mono">
                  Submit New Block Requisition
                </h3>
                <p className="text-[11px] text-slate-500">
                  Transmitted directly to Central Planning & Sr. DOM for corridor evaluation
                </p>
              </div>
            </div>
            <span className="px-2.5 py-1 rounded bg-emerald-50 text-emerald-700 text-[11px] font-mono font-bold border border-emerald-200">
              Department: {userDepartment || user?.department || 'Engineering'}
            </span>
          </div>

          <form onSubmit={handleCreateSubmit} className="space-y-4 text-xs">
            {/* Maintenance Taxonomy Selector Banner */}
            <div className="flex items-center justify-between p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div className="flex items-center gap-2">
                <Shield className="w-4 h-4 text-rail-800" />
                <div>
                  <div className="font-bold text-slate-800">
                    {formData.defectType || 'Track Maintenance'}
                  </div>
                  <div className="text-[11px] text-slate-500 font-mono">
                    Taxonomy Subtype: {formData.maintenanceSubtype} ({formData.maintenanceType})
                  </div>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setIsTaxonomyOpen(true)}
                className="px-3 py-1.5 bg-white hover:bg-slate-50 border border-slate-300 text-rail-900 rounded-md font-semibold text-xs shadow-xs transition-all flex items-center gap-1.5"
              >
                <span>Browse Railway Taxonomy</span>
                <ArrowRight className="w-3 h-3 text-rail-700" />
              </button>
            </div>

            {/* Dependent Location Hierarchy */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Railway Zone
                </label>
                <select
                  value={formData.zone || 'NR'}
                  onChange={(e) => {
                    const zone = e.target.value;
                    const div = zone === 'NR' ? 'Delhi' : zone === 'NCR' ? 'Prayagraj' : zone === 'WR' ? 'Mumbai Central' : 'Kharagpur';
                    const corr = zone === 'NR' ? 'NDLS-GZB' : zone === 'NCR' ? 'DDU-PRYJ' : zone === 'WR' ? 'BCT-ST' : 'HWH-KGP';
                    setFormData({
                      ...formData,
                      zone,
                      division: div,
                      corridor: corr,
                      section: corr,
                      location: `${zone}/${div}/${corr} - Km 12/4-14/8 (${formData.trackAsset || 'UP Main Line'})`
                    });
                  }}
                  className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
                >
                  <option value="NR">NR - Northern Railway</option>
                  <option value="NCR">NCR - North Central Railway</option>
                  <option value="WR">WR - Western Railway</option>
                  <option value="SER">SER - South Eastern Railway</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Division
                </label>
                <input
                  type="text"
                  readOnly
                  value={formData.division || 'Delhi'}
                  className="w-full p-2 bg-slate-100 border border-slate-200 rounded-md text-slate-600 font-medium"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Corridor Section *
                </label>
                <select
                  value={formData.corridor}
                  onChange={(e) => {
                    const corr = e.target.value;
                    setFormData({
                      ...formData,
                      corridor: corr,
                      section: corr,
                      location: `${formData.zone || 'NR'}/${formData.division || 'Delhi'}/${corr} - Km 12/4-14/8 (${formData.trackAsset || 'UP Main Line'})`
                    });
                  }}
                  className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
                >
                  {CORRIDORS.map(c => (
                    <option key={c.id} value={c.id}>{c.id} - {c.name}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Track / Asset Line *
                </label>
                <select
                  value={formData.trackAsset || 'UP Main Line'}
                  onChange={(e) => {
                    const track = e.target.value;
                    setFormData({
                      ...formData,
                      trackAsset: track,
                      location: `${formData.zone || 'NR'}/${formData.division || 'Delhi'}/${formData.corridor} - ${track}`
                    });
                  }}
                  className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
                >
                  <option value="UP Main Line">UP Main Line</option>
                  <option value="DN Main Line">DN Main Line</option>
                  <option value="Line 3 Loop">Line 3 Loop</option>
                  <option value="Yard Siding">Yard Siding</option>
                  <option value="OHE Cantilever Cant-14">OHE Cantilever Cant-14</option>
                  <option value="Point Machine 112A">Point Machine 112A</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                Resolved Physical Location String (Authoritative SSOT) *
              </label>
              <input
                type="text"
                required
                value={formData.location}
                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none font-mono text-xs"
              />
            </div>

            <div>
              <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                Detailed Scope of Work & Machinery Requirements *
              </label>
              <textarea
                rows={2}
                required
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="Specify track tampers, OHE tower wagons, personnel clearance, speed restrictions..."
                className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
              />
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Preferred Date
                </label>
                <input
                  type="date"
                  value={formData.preferredDate}
                  onChange={(e) => setFormData({ ...formData, preferredDate: e.target.value })}
                  className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none font-mono"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Preferred Time Window
                </label>
                <input
                  type="text"
                  value={formData.preferredWindow}
                  onChange={(e) => setFormData({ ...formData, preferredWindow: e.target.value })}
                  placeholder="01:30 - 04:30"
                  className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none font-mono"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Duration (Hours)
                </label>
                <input
                  type="number"
                  step="0.5"
                  min="0.5"
                  max="6"
                  value={formData.durationHours}
                  onChange={(e) => setFormData({ ...formData, durationHours: parseFloat(e.target.value) })}
                  className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none font-mono"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Asset Condition *
                </label>
                <select
                  value={formData.assetCondition}
                  onChange={(e) => setFormData({ ...formData, assetCondition: e.target.value })}
                  className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
                >
                  <option value="CRITICAL">Critical (Imminent Equipment / Rail Failure)</option>
                  <option value="POOR">Poor / Degraded (Below Tolerance)</option>
                  <option value="FAIR">Fair (Scheduled Preventive)</option>
                  <option value="GOOD">Good (Routine Inspection)</option>
                </select>
              </div>
            </div>

            {/* Factual Operational Inputs for System Priority Engine Calculation */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Defect Safety Severity *
                </label>
                <select
                  value={formData.severity || 'High'}
                  onChange={(e) => setFormData({ ...formData, severity: e.target.value })}
                  className="w-full p-2 bg-white border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
                >
                  <option value="Critical">Critical (Immediate Safety Hazard)</option>
                  <option value="High">High (Urgent Maintenance Backlog)</option>
                  <option value="Medium">Medium (Scheduled Safety Tolerance)</option>
                  <option value="Low">Low (Preventive Routine)</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Traffic Disruption Impact *
                </label>
                <select
                  value={formData.trafficImpactStatus || 'Line Closed'}
                  onChange={(e) => setFormData({ ...formData, trafficImpactStatus: e.target.value })}
                  className="w-full p-2 bg-white border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
                >
                  <option value="Line Closed">Line Closed / Complete Block</option>
                  <option value="Regulated">Regulated / Diverted Movement</option>
                  <option value="Zero Delay">Zero Delay / Off-Peak Execution</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-slate-700 uppercase tracking-wider mb-1">
                  Maintenance Backlog (Overdue Days)
                </label>
                <input
                  type="number"
                  min="0"
                  max="90"
                  value={formData.overdueDays || 0}
                  onChange={(e) => setFormData({ ...formData, overdueDays: parseInt(e.target.value) || 0 })}
                  className="w-full p-2 bg-white border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none font-mono"
                />
              </div>
            </div>


            <div className="flex flex-wrap items-center justify-between gap-4 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div className="flex items-center gap-6">
                <label className="flex items-center gap-2 cursor-pointer font-medium text-slate-700">
                  <input
                    type="checkbox"
                    checked={formData.requiresTrafficBlock}
                    onChange={(e) => setFormData({ ...formData, requiresTrafficBlock: e.target.checked })}
                    className="rounded border-slate-300 text-rail-800 focus:ring-rail-700"
                  />
                  <span>Traffic Block Required</span>
                </label>

                <label className="flex items-center gap-2 cursor-pointer font-medium text-slate-700">
                  <input
                    type="checkbox"
                    checked={formData.requiresPowerBlock}
                    onChange={(e) => setFormData({ ...formData, requiresPowerBlock: e.target.checked })}
                    className="rounded border-slate-300 text-rail-800 focus:ring-rail-700"
                  />
                  <span>25kV Power Block Required</span>
                </label>
              </div>

              <button
                type="submit"
                className="px-5 py-2 bg-rail-900 hover:bg-rail-800 text-white font-bold rounded-lg shadow-sm transition-all flex items-center gap-1.5"
              >
                <Plus className="w-3.5 h-3.5 text-ir-saffron" />
                <span>Submit Requisition to Central Planning</span>
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Admin Multi-Department Filter Bar */}
      {isPlannerAdmin && (
        <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-sm grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3">
          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">
              Department
            </label>
            <select
              value={departmentFilter}
              onChange={(e) => setDepartmentFilter(e.target.value)}
              className="w-full text-xs p-1.5 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
            >
              <option value="ALL">All Departments (3)</option>
              <option value="Engineering">Engineering (TMS)</option>
              <option value="Traction Distribution">Traction Distribution (TDMS)</option>
              <option value="Signal & Telecom">Signal & Telecom (SMMS)</option>
            </select>
          </div>

          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">
              Corridor
            </label>
            <select
              value={corridorFilter}
              onChange={(e) => setCorridorFilter(e.target.value)}
              className="w-full text-xs p-1.5 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
            >
              <option value="ALL">All HDN Corridors</option>
              {CORRIDORS.map((c) => (
                <option key={c.id} value={c.id}>{c.id} ({c.name.split('(')[0]})</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">
              Severity
            </label>
            <select
              value={severityFilter}
              onChange={(e) => setSeverityFilter(e.target.value)}
              className="w-full text-xs p-1.5 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
            >
              <option value="ALL">All Severities</option>
              <option value="Critical">Critical (P1)</option>
              <option value="High">High (P2)</option>
              <option value="Medium">Medium (P3)</option>
              <option value="Low">Low (P4)</option>
            </select>
          </div>

          <div>
            <label className="block text-[10px] font-bold text-slate-500 uppercase tracking-wider mb-1">
              Status
            </label>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="w-full text-xs p-1.5 bg-slate-50 border border-slate-300 rounded-md focus:ring-1 focus:ring-rail-700 focus:outline-none"
            >
              <option value="ALL">All Statuses</option>
              <option value="Pending">Pending</option>
              <option value="Under Review">Under Review</option>
              <option value="Approved">Approved</option>
              <option value="Scheduled">Scheduled</option>
              <option value="Rejected">Rejected</option>
            </select>
          </div>
        </div>
      )}

      {/* Requisitions & Approval Status Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-card p-4 space-y-3">
        <div className="flex items-center justify-between pb-2 border-b border-slate-100">
          <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider font-mono">
            {isPlannerAdmin ? "Central Block Backlog Register" : "My Department's Submitted Requisitions & Approval Status"}
          </h3>
          <span className="text-[11px] text-slate-500 font-mono">
            {isPlannerAdmin ? "Live Cross-Departmental Log" : "Official Sanction Status from Sr. DOM"}
          </span>
        </div>

        <DataTable
          columns={columns}
          data={departmentTasks}
          loading={loading}
          pageSize={8}
          searchKeys={['id', 'description', 'location', 'defectType', 'corridor']}
          searchPlaceholder={isPlannerAdmin ? "Search by ID, defect, location, or corridor..." : "Search my department requisitions..."}
          onRowClick={(row) => setSelectedTask(row)}
        />
      </div>

      {/* View Detail Modal */}
      {selectedTask && (
        <Modal
          isOpen={Boolean(selectedTask)}
          onClose={() => setSelectedTask(null)}
          title={`Block Request Detail: ${selectedTask.id}`}
          subtitle={`Corridor: ${selectedTask.corridor} • Status: ${selectedTask.status}`}
          footer={
            <div className="flex items-center justify-between w-full">
              <div className="text-xs text-slate-500">
                {isPlannerAdmin && (selectedTask.priorityScore !== undefined && selectedTask.priorityScore !== null) ? (
                  <span>
                    System Priority: <strong className="font-mono text-slate-900">{selectedTask.priorityScore}/100</strong>{' '}
                    <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-bold ml-1">
                      {selectedTask.priorityBand || 'BAND N/A'}
                    </span>
                  </span>
                ) : (
                  <span>
                    Sanction Status: <strong className="font-mono text-slate-900">{selectedTask.status}</strong>
                  </span>
                )}
              </div>
              <button
                onClick={() => setSelectedTask(null)}
                className="px-4 py-1.5 bg-rail-900 text-white rounded text-xs font-semibold hover:bg-rail-800 transition-colors"
              >
                Close View
              </button>
            </div>
          }
        >
          <div className="space-y-4 text-xs">
            {/* Admin-Only Priority Engine Card */}
            {isPlannerAdmin && (selectedTask.priorityScore !== undefined && selectedTask.priorityScore !== null) && (
              <div className="p-3.5 bg-amber-50/70 border border-amber-200 rounded-lg space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-1.5">
                    <Shield className="w-4 h-4 text-amber-700" />
                    <span className="font-bold text-amber-950 uppercase tracking-wider text-[11px]">
                      System-Calculated Priority (Planner Admin Confidential)
                    </span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-200 text-amber-900">
                      Score: {selectedTask.priorityScore}/100
                    </span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-amber-700 text-white">
                      {selectedTask.priorityBand || 'BAND N/A'}
                    </span>
                  </div>
                </div>

                {selectedTask.priorityRationale && (
                  <p className="text-[11px] text-amber-900/90 leading-relaxed font-mono bg-white/80 p-2 rounded border border-amber-200/60">
                    {selectedTask.priorityRationale}
                  </p>
                )}

                {selectedTask.priorityBreakdown && (
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-1.5 text-[10px]">
                    <div className="bg-white/90 p-1.5 rounded border border-amber-100">
                      <span className="text-slate-400 block">Subtype Base:</span>
                      <strong className="text-slate-800 font-mono">+{selectedTask.priorityBreakdown.subtype_base || 0} pts</strong>
                    </div>
                    <div className="bg-white/90 p-1.5 rounded border border-amber-100">
                      <span className="text-slate-400 block">Severity:</span>
                      <strong className="text-slate-800 font-mono">+{selectedTask.priorityBreakdown.defect_severity || 0} pts</strong>
                    </div>
                    <div className="bg-white/90 p-1.5 rounded border border-amber-100">
                      <span className="text-slate-400 block">Traffic Impact:</span>
                      <strong className="text-slate-800 font-mono">+{selectedTask.priorityBreakdown.traffic_impact || 0} pts</strong>
                    </div>
                    <div className="bg-white/90 p-1.5 rounded border border-amber-100">
                      <span className="text-slate-400 block">Asset Cond.:</span>
                      <strong className="text-slate-800 font-mono">+{selectedTask.priorityBreakdown.asset_condition || 0} pts</strong>
                    </div>
                  </div>
                )}
                <div className="text-[10px] text-amber-700/80 flex items-center justify-between pt-1 border-t border-amber-200/50">
                  <span>Engine: v3.0 Authoritative Deterministic CSP Urgency Order</span>
                  <span>Calculated: {selectedTask.priorityCalculatedAt ? new Date(selectedTask.priorityCalculatedAt).toLocaleTimeString() : 'Dynamic'}</span>
                </div>
              </div>
            )}

            {/* Factual Operational Details */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Department</div>
                <div className="mt-1"><DepartmentBadge department={selectedTask.department} /></div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Defect Severity</div>
                <div className="mt-1"><PriorityBadge severity={selectedTask.severity} /></div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Requested Date</div>
                <div className="font-semibold text-slate-800 mt-1">{selectedTask.requestedDate || selectedTask.preferredDate}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase font-semibold">Duration Required</div>
                <div className="font-semibold text-slate-800 mt-1">{selectedTask.durationHours} Hours</div>
              </div>
            </div>

            <div>
              <div className="text-[10px] text-slate-400 uppercase font-semibold mb-1">Defect Specification / Maintenance Type</div>
              <div className="p-3 bg-slate-50 rounded border border-slate-200 font-medium text-slate-900">
                {selectedTask.defectType} {selectedTask.maintenanceSubtype ? `(${selectedTask.maintenanceSubtype})` : ''}
              </div>
            </div>

            <div>
              <div className="text-[10px] text-slate-400 uppercase font-semibold mb-1">Location & Section</div>
              <div className="p-3 bg-slate-50 rounded border border-slate-200 font-medium text-slate-900">
                {selectedTask.location || `${selectedTask.corridor} Corridor`}
              </div>
            </div>

            <div>
              <div className="text-[10px] text-slate-400 uppercase font-semibold mb-1">Detailed Technical Description</div>
              <div className="p-3 bg-slate-100 rounded text-slate-800 leading-relaxed">
                {selectedTask.description}
              </div>
            </div>

            <div className="grid grid-cols-3 gap-2 text-center p-3 bg-slate-50 rounded border border-slate-200">
              <div>
                <div className="text-[10px] text-slate-400 uppercase">Traffic Block</div>
                <div className="font-bold text-slate-800 mt-0.5">{selectedTask.requiresTrafficBlock ? 'Required (Tracks Closed)' : 'Not Required'}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase">25kV Power Block</div>
                <div className="font-bold text-slate-800 mt-0.5">{selectedTask.requiresPowerBlock ? 'Required (OHE Isolated)' : 'Not Required'}</div>
              </div>
              <div>
                <div className="text-[10px] text-slate-400 uppercase">Speed Restriction</div>
                <div className="font-bold text-slate-800 mt-0.5">{selectedTask.speedRestrictionKmph ? `${selectedTask.speedRestrictionKmph} km/h Caution` : 'Normal Speed'}</div>
              </div>
            </div>
          </div>
        </Modal>
      )}

      {/* Edit Request Modal */}
      {isEditOpen && taskToEdit && (
        <Modal
          isOpen={isEditOpen}
          onClose={() => setIsEditOpen(false)}
          title={`Edit Request: ${taskToEdit.id}`}
          subtitle="Modify operational parameters before automated scheduling"
          maxWidth="max-w-xl"
          footer={
            <>
              <button
                type="button"
                onClick={() => setIsEditOpen(false)}
                className="px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-100 rounded-md border border-slate-300"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleEditSubmit}
                className="px-4 py-1.5 text-xs font-semibold text-white bg-rail-900 hover:bg-rail-800 rounded-md shadow-sm"
              >
                Save Changes
              </button>
            </>
          }
        >
          <div className="space-y-3 text-xs">
            <div>
              <label className="block font-semibold text-slate-700 mb-1">Status</label>
              <select
                value={taskToEdit.status}
                onChange={(e) => setTaskToEdit({ ...taskToEdit, status: e.target.value })}
                className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md"
              >
                <option value="Pending">Pending</option>
                <option value="Under Review">Under Review</option>
                <option value="Approved">Approved</option>
                <option value="Scheduled">Scheduled</option>
                <option value="Rejected">Rejected</option>
              </select>
            </div>
            <div>
              <label className="block font-semibold text-slate-700 mb-1">Severity</label>
              <select
                value={taskToEdit.severity}
                onChange={(e) => setTaskToEdit({ ...taskToEdit, severity: e.target.value })}
                className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md"
              >
                <option value="Critical">Critical</option>
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>
            </div>
            <div>
              <label className="block font-semibold text-slate-700 mb-1">Location</label>
              <input
                type="text"
                value={taskToEdit.location}
                onChange={(e) => setTaskToEdit({ ...taskToEdit, location: e.target.value })}
                className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md"
              />
            </div>
            <div>
              <label className="block font-semibold text-slate-700 mb-1">Description</label>
              <textarea
                rows={3}
                value={taskToEdit.description}
                onChange={(e) => setTaskToEdit({ ...taskToEdit, description: e.target.value })}
                className="w-full p-2 bg-slate-50 border border-slate-300 rounded-md"
              />
            </div>
          </div>
        </Modal>
      )}

      {/* Structured Taxonomy Modal */}
      <MaintenanceTypeModal
        isOpen={isTaxonomyOpen}
        onClose={() => setIsTaxonomyOpen(false)}
        currentSubtype={formData.maintenanceSubtype}
        onSelect={(selected) => {
          setFormData({
            ...formData,
            maintenanceType: selected.category,
            maintenanceSubtype: selected.subtype,
            defectType: selected.name,
            durationHours: selected.durationHours,
            speedRestrictionKmph: selected.speedRestrictionKmph,
            requiresTrafficBlock: selected.requiresTrafficBlock,
            requiresPowerBlock: selected.requiresPowerBlock
          });
        }}
      />
    </div>
  );
};
