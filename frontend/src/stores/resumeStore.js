import { create } from 'zustand';
import { resumeApi } from '../api/resumes';

export const useResumeStore = create((set, get) => ({
  resumes: [],
  currentResume: null,
  total: 0,
  page: 1,
  pageSize: 20,
  loading: false,
  uploading: false,
  error: null,

  fetchResumes: async (page = 1) => {
    set({ loading: true, error: null });
    try {
      const res = await resumeApi.list(page, get().pageSize);
      set({
        resumes: res.data.resumes,
        total: res.data.total,
        page: res.data.page,
        loading: false,
      });
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch resumes', loading: false });
    }
  },

  fetchResume: async (id) => {
    set({ loading: true, error: null });
    try {
      const res = await resumeApi.get(id);
      set({ currentResume: res.data, loading: false });
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Failed to fetch resume', loading: false });
      return null;
    }
  },

  uploadResume: async (file) => {
    set({ uploading: true, error: null });
    try {
      const res = await resumeApi.upload(file);
      const newResume = res.data;
      set((state) => ({
        resumes: [newResume, ...state.resumes],
        total: state.total + 1,
        uploading: false,
      }));
      return newResume;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Upload failed', uploading: false });
      return null;
    }
  },

  uploadBulk: async (file) => {
    set({ uploading: true, error: null });
    try {
      const res = await resumeApi.uploadBulk(file);
      await get().fetchResumes(1);
      set({ uploading: false });
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Bulk upload failed', uploading: false });
      return null;
    }
  },

  deleteResume: async (id) => {
    try {
      await resumeApi.delete(id);
      set((state) => ({
        resumes: state.resumes.filter((r) => r.id !== id),
        total: state.total - 1,
      }));
      return true;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Delete failed' });
      return false;
    }
  },

  reparseResume: async (id) => {
    set({ loading: true });
    try {
      const res = await resumeApi.reparse(id);
      set((state) => ({
        resumes: state.resumes.map((r) => (r.id === id ? res.data : r)),
        currentResume: state.currentResume?.id === id ? res.data : state.currentResume,
        loading: false,
      }));
      return res.data;
    } catch (err) {
      set({ error: err.response?.data?.detail || 'Reparse failed', loading: false });
      return null;
    }
  },

  clearError: () => set({ error: null }),
}));
