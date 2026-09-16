import { apiClient, USE_MOCK } from './apiClient';
import { taskService } from './taskService';

export const priorityService = {
  /**
   * Fetches deterministic priority scores and rankings.
   * Strictly authorized only for PLANNER_ADMIN users.
   */
  async getPriorityScores() {
    if (!USE_MOCK) {
      const res = await apiClient.get('/priority/ranking');
      if (res) {
        return res.map((task, idx) => ({
          ...task,
          rank: idx + 1
        }));
      }
    }

    const tasks = await taskService.getTasks();
    const sorted = [...tasks].sort((a, b) => (b.priorityScore || 0) - (a.priorityScore || 0));

    return sorted.map((task, idx) => ({
      ...task,
      rank: idx + 1
    }));
  },

  /**
   * Calls the authoritative backend priority engine.
   * Strictly authorized only for PLANNER_ADMIN governance inspection.
   */
  async calculateSystemPriority(params) {
    if (!USE_MOCK) {
      const res = await apiClient.post('/priority/calculate', params);
      if (res) return res;
    }
    return {
      priorityScore: 80,
      priorityLevel: 'High',
      priorityBand: 'HIGH',
      breakdown: {
        maintenanceCriticality: 35,
        defectSeverity: 20,
        trafficImpact: 10,
        assetCondition: 8,
        overdue: 2,
        corridorDensity: 5,
        emergency: 0,
        total: 80
      },
      rationale: 'Priority was calculated automatically from the maintenance work type, safety severity, traffic impact, asset condition, maintenance backlog and corridor criticality.',
      reasons: ['Track geometry restoration priority', 'HDN-1 high-density corridor weight']
    };
  }
};
