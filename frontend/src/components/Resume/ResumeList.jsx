import { useEffect } from 'react';
import { useResumeStore } from '../../stores/resumeStore';
import ResumeCard from './ResumeCard';
import Loading from '../Common/Loading';
import toast from 'react-hot-toast';

export default function ResumeList({ onViewResume }) {
  const { resumes, total, page, pageSize, loading, fetchResumes, deleteResume, reparseResume } =
    useResumeStore();

  useEffect(() => {
    fetchResumes(1);
  }, [fetchResumes]);

  const handleDelete = async (id) => {
    if (!window.confirm('Are you sure you want to delete this resume?')) return;
    const success = await deleteResume(id);
    if (success) toast.success('Resume deleted');
    else toast.error('Failed to delete resume');
  };

  const handleReparse = async (id) => {
    const result = await reparseResume(id);
    if (result) toast.success('Resume re-parsed successfully');
    else toast.error('Re-parse failed');
  };

  const totalPages = Math.ceil(total / pageSize);

  if (loading && resumes.length === 0) return <Loading message="Loading resumes..." />;

  if (resumes.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">No resumes uploaded yet. Upload some resumes to get started.</p>
      </div>
    );
  }

  return (
    <div>
      <div className="space-y-3">
        {resumes.map((resume) => (
          <ResumeCard
            key={resume.id}
            resume={resume}
            onView={onViewResume}
            onDelete={handleDelete}
            onReparse={handleReparse}
          />
        ))}
      </div>
      {totalPages > 1 && (
        <div className="flex justify-center gap-2 mt-6">
          {Array.from({ length: totalPages }, (_, i) => i + 1).map((p) => (
            <button
              key={p}
              onClick={() => fetchResumes(p)}
              className={`px-3 py-1.5 rounded-lg text-sm ${
                p === page
                  ? 'bg-primary-600 text-white'
                  : 'bg-white text-gray-600 border border-gray-300 hover:bg-gray-50'
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
