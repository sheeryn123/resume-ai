import { create } from 'zustand';
import { jobApi } from '../api/jobs';

export const useJobStore = create((set, get) => ({
  jobs: [],
  currentJob: null,
  total: 0,
  loading: false,
  error: null,

  fetchJobs: async (activeOnly = false) => {
    set({ loading: true, error: null });
    try {
      const res = await jobApi.list(activeOnly);
      set({ jobs: res.data.jobs, total: res.data.total, loading: false });
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch jobs', loading: false });
    }
  },

  fetchJob: async (id) => {
    set({ loading: true, error: null });
    try {
      const res = await jobApi.get(id);
      set({ currentJob: res.data, loading: false });
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch job', loading: false });
      return null;
    }
  },

  createJob: async (data) => {
    set({ loading: true, error: null });
    try {
      const res = await jobApi.create(data);
      set((state) => ({
        jobs: [res.data, ...state.jobs],
        total: state.total + 1,
        loading: false,
      }));
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to create job', loading: false });
      return null;
    }
  },

  updateJob: async (id, data) => {
    set({ loading: true, error: null });
    try {
      const res = await jobApi.update(id, data);
      set((state) => ({
        jobs: state.jobs.map((j) => (j.id === id ? res.data : j)),
        currentJob: state.currentJob?.id === id ? res.data : state.currentJob,
        loading: false,
      }));
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to update job', loading: false });
      return null;
    }
  },

  deleteJob: async (id) => {
    try {
      await jobApi.delete(id);
      set((state) => ({
        jobs: state.jobs.filter((j) => j.id !== id),
        total: state.total - 1,
      }));
      return true;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Delete failed' });
      return false;
    }
  },

  clearError: () => set({ error: null }),
}));
