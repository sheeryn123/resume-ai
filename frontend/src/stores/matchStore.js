import { create } from 'zustand';
import { matchingApi } from '../api/matching';

export const useMatchStore = create((set) => ({
  ranking: null,
  comparison: null,
  matchDetail: null,
  loading: false,
  error: null,

  runMatch: async (data) => {
    set({ loading: true, error: null });
    try {
      const res = await matchingApi.match(data);
      set({ loading: false });
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Matching failed', loading: false });
      return null;
    }
  },

  fetchRanking: async (jobId) => {
    set({ loading: true, error: null });
    try {
      const res = await matchingApi.getRanking(jobId);
      set({ ranking: res.data, loading: false });
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch ranking', loading: false });
      return null;
    }
  },

  fetchComparison: async (jobId, resumeIds) => {
    set({ loading: true, error: null });
    try {
      const res = await matchingApi.compare(jobId, resumeIds);
      set({ comparison: res.data, loading: false });
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Comparison failed', loading: false });
      return null;
    }
  },

  fetchMatchDetail: async (matchId) => {
    set({ loading: true, error: null });
    try {
      const res = await matchingApi.getDetail(matchId);
      set({ matchDetail: res.data, loading: false });
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch details', loading: false });
      return null;
    }
  },

  clearRanking: () => set({ ranking: null }),
  clearComparison: () => set({ comparison: null }),
  clearError: () => set({ error: null }),
}));
