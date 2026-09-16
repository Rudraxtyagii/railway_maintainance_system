import React, { useState, useEffect } from 'react';
import { Wrench, Zap, Radio, Shield, ArrowRight } from 'lucide-react';
import { Modal } from './Modal';
import { corridorService } from '../../services/corridorService';

export const MaintenanceTypeModal = ({ isOpen, onClose, onSelect, currentSubtype }) => {
  const [taxonomy, setTaxonomy] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState('TRACK');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (isOpen) {
      loadTaxonomy();
    }
  }, [isOpen]);

  const loadTaxonomy = async () => {
    try {
      setLoading(true);
      const data = await corridorService.getTaxonomy();
      if (data && Object.keys(data).length > 0) {
        setTaxonomy(data);
      }
    } catch (err) {
      console.error('Failed to load taxonomy:', err);
    } finally {
      setLoading(false);
    }
  };

  const fallbackTaxonomy = {
    TRACK: {
      category_name: 'Track Maintenance (Civil / P-Way)',
      subtypes: {
        DEEP_SCREENING_BCM: {
          name: 'Ballast Cleaning Machine (BCM) Deep Screening',
          typical_duration_hours: 4.0,
          speed_restriction_kmph: 20,
          requires_traffic_block: true,
          requires_power_block: false,
          safety_rules: ['IRPWM Para 238', 'Initial packing speed restriction 20 kmph']
        },
        TRACK_RELAYING_TRT: {
          name: 'Track Relaying Train (TRT) Concrete Sleeper Renewal',
          typical_duration_hours: 4.0,
          speed_restriction_kmph: 30,
          requires_traffic_block: true,
          requires_power_block: true,
          safety_rules: ['IRPWM Para 308', 'OHE isolation required for crane boom clearance']
        },
        TAMPING_CSM: {
          name: 'Continuous Tamping (CSM/09-3X)',
          typical_duration_hours: 3.0,
          speed_restriction_kmph: 45,
          requires_traffic_block: true,
          requires_power_block: false,
          safety_rules: ['Tamping run speed 45 kmph', 'Optical leveling clearance']
        },
        RAIL_GRINDING_RGM: {
          name: 'Rail Grinding Machine (RGM) Profile Restoration',
          typical_duration_hours: 3.5,
          speed_restriction_kmph: 50,
          requires_traffic_block: true,
          requires_power_block: false,
          safety_rules: ['Spark shield deployment', 'Fire extinguisher readiness']
        }
      }
    },
    TRD: {
      category_name: 'Traction Distribution (25kV AC OHE)',
      subtypes: {
        OHE_CANTILEVER_ADJUSTMENT: {
          name: 'Cantilever Assembly Replacement & Stagger Tuning',
          typical_duration_hours: 2.5,
          speed_restriction_kmph: 0,
          requires_traffic_block: false,
          requires_power_block: true,
          safety_rules: ['ACTM Rule 17.03', 'Mandatory 2.0m isolation clearance from live lines']
        },
        CONTACT_WIRE_RENEWAL: {
          name: 'Contact & Catenary Wire Stringing / Replacement',
          typical_duration_hours: 4.0,
          speed_restriction_kmph: 30,
          requires_traffic_block: true,
          requires_power_block: true,
          safety_rules: ['ACTM Rule 17.05', 'Earthing discharge rods UP & DN bounds']
        },
        INSULATOR_WASHING: {
          name: 'High-Pressure Hot-Line Insulator De-pollution',
          typical_duration_hours: 2.0,
          speed_restriction_kmph: 0,
          requires_traffic_block: false,
          requires_power_block: true,
          safety_rules: ['Conductivity test of wash water', 'TPC block sanction']
        }
      }
    },
    SIGNALLING: {
      category_name: 'Signaling & Telecommunication (S&T)',
      subtypes: {
        POINT_MACHINE_OVERHAUL: {
          name: 'Point Machine (143mm stroke) Overhaul & Testing',
          typical_duration_hours: 2.0,
          speed_restriction_kmph: 15,
          requires_traffic_block: true,
          requires_power_block: false,
          safety_rules: ['Signal disconnection notice Form S&T-T.351', 'Facing point lock verification']
        },
        AXLE_COUNTER_RESET: {
          name: 'Multi-Section Digital Axle Counter (MSDAC) Calibration',
          typical_duration_hours: 1.5,
          speed_restriction_kmph: 0,
          requires_traffic_block: true,
          requires_power_block: false,
          safety_rules: ['Track circuit shunting test', 'Red aspect clamp check']
        },
        EI_INTERLOCKING_TEST: {
          name: 'Electronic Interlocking (EI) Software Integrity Test',
          typical_duration_hours: 3.0,
          speed_restriction_kmph: 15,
          requires_traffic_block: true,
          requires_power_block: false,
          safety_rules: ['G&SR Station Working Rules (SWR)', 'Non-interlocked working protocols']
        }
      }
    },
    CIVIL: {
      category_name: 'Civil & Bridge Infrastructure',
      subtypes: {
        GIRDER_REPLACEMENT: {
          name: 'Steel Bridge Girder De-launching & Regirdering',
          typical_duration_hours: 4.0,
          speed_restriction_kmph: 10,
          requires_traffic_block: true,
          requires_power_block: true,
          safety_rules: ['IR Bridge Manual 1998', 'Camber verification & deflector installation']
        },
        CULVERT_REHABILITATION: {
          name: 'Slab Culvert Reconstruction & Precast Box Insertion',
          typical_duration_hours: 3.5,
          speed_restriction_kmph: 20,
          requires_traffic_block: true,
          requires_power_block: false,
          safety_rules: ['Temporary RH girder insertion', 'Speed restriction 20 kmph']
        }
      }
    }
  };

  const activeTaxonomy = taxonomy || fallbackTaxonomy;
  const categories = Object.keys(activeTaxonomy);
  const currentCategoryData = activeTaxonomy[selectedCategory] || {};
  const subtypes = currentCategoryData.subtypes || {};

  const handleSelectSubtype = (subtypeKey, sub) => {
    onSelect({
      category: selectedCategory,
      categoryName: currentCategoryData.category_name,
      subtype: subtypeKey,
      name: sub.name,
      durationHours: sub.typical_duration_hours,
      speedRestrictionKmph: sub.speed_restriction_kmph,
      requiresTrafficBlock: sub.requires_traffic_block,
      requiresPowerBlock: sub.requires_power_block,
      safetyRules: sub.safety_rules || []
    });
    onClose();
  };

  return (
    <Modal isOpen={isOpen} onClose={onClose} title='Select Railway Maintenance Taxonomy' size='xl'>
      <div className='space-y-4'>
        <p className='text-xs text-slate-500'>
          Choose an authoritative Indian Railways maintenance type and work category. Default safety requirements, duration, and speed restrictions will automatically calibrate.
        </p>

        <div className='grid grid-cols-2 md:grid-cols-4 gap-2 border-b border-slate-200 pb-2'>
          {categories.map((catKey) => {
            const cat = activeTaxonomy[catKey];
            const isSelected = selectedCategory === catKey;
            return (
              <button
                key={catKey}
                type='button'
                onClick={() => setSelectedCategory(catKey)}
                className={`flex items-center gap-2 p-2.5 rounded-lg text-left text-xs font-semibold transition-all ${
                  isSelected ? 'bg-rail-800 text-white shadow-sm' : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                }`}
              >
                {catKey === 'TRACK' && <Wrench className='w-4 h-4 text-emerald-400' />}
                {catKey === 'TRD' && <Zap className='w-4 h-4 text-amber-400' />}
                {catKey === 'SIGNALLING' && <Radio className='w-4 h-4 text-cyan-400' />}
                {catKey === 'CIVIL' && <Shield className='w-4 h-4 text-rose-400' />}
                <span className='truncate'>{cat.category_name?.split('(')[0] || catKey}</span>
              </button>
            );
          })}
        </div>

        <div className='space-y-3 max-h-96 overflow-y-auto pr-1'>
          {Object.entries(subtypes).map(([subKey, sub]) => {
            const isCurrent = currentSubtype === subKey;
            return (
              <div
                key={subKey}
                onClick={() => handleSelectSubtype(subKey, sub)}
                className={`p-3.5 rounded-lg border transition-all cursor-pointer hover:border-rail-700 hover:shadow-sm ${
                  isCurrent ? 'border-rail-800 bg-rail-50/40' : 'border-slate-200 bg-white'
                }`}
              >
                <div className='flex items-start justify-between gap-3'>
                  <div className='space-y-1'>
                    <div className='flex items-center gap-2'>
                      <span className='font-bold text-xs text-rail-900'>{sub.name}</span>
                      <span className='text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200'>
                        {subKey}
                      </span>
                    </div>

                    <div className='flex flex-wrap items-center gap-2 text-[11px] pt-1 text-slate-600'>
                      <span className='font-semibold text-slate-700'>Duration: {sub.typical_duration_hours}h</span>
                      <span>•</span>
                      <span>Speed Restriction: {sub.speed_restriction_kmph ? `${sub.speed_restriction_kmph} km/h` : 'None'}</span>
                      <span>•</span>
                      <span className={sub.requires_traffic_block ? 'text-amber-700 font-semibold' : 'text-slate-500'}>
                        Traffic Block: {sub.requires_traffic_block ? 'Required' : 'No'}
                      </span>
                      <span>•</span>
                      <span className={sub.requires_power_block ? 'text-rose-700 font-semibold' : 'text-slate-500'}>
                        25kV OHE Isolation: {sub.requires_power_block ? 'Required' : 'No'}
                      </span>
                    </div>

                    {sub.safety_rules && sub.safety_rules.length > 0 && (
                      <div className='flex flex-wrap gap-1.5 pt-1.5'>
                        {sub.safety_rules.map((rule, idx) => (
                          <span
                            key={idx}
                            className='inline-flex items-center gap-1 text-[10px] px-2 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200'
                          >
                            <Shield className='w-2.5 h-2.5 text-amber-600' />
                            {rule}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  <button
                    type='button'
                    className='px-3 py-1.5 bg-rail-800 hover:bg-rail-900 text-white rounded text-xs font-semibold flex items-center gap-1 shrink-0'
                  >
                    <span>Apply</span>
                    <ArrowRight className='w-3 h-3' />
                  </button>
                </div>
              </div>
            );
          })}
        </div>

        <div className='flex justify-end pt-2 border-t border-slate-200'>
          <button
            type='button'
            onClick={onClose}
            className='px-4 py-1.5 text-xs font-semibold text-slate-600 hover:text-slate-800 hover:bg-slate-100 rounded-md'
          >
            Cancel
          </button>
        </div>
      </div>
    </Modal>
  );
};
