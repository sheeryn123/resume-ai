import { useEffect } from 'react';
import { useJobStore } from '../../stores/jobStore';
import JobCard from './JobCard';
import Loading from '../Common/Loading';
import toast from 'react-hot-toast';

export default function JobList({ onEdit, onSelect }) {
  const { jobs, loading, fetchJobs, deleteJob } = useJobStore();

  useEffect(() => {
    fetchJobs();
  }, [fetchJobs]);

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this job description?')) return;
    const success = await deleteJob(id);
    if (success) toast.success('Job deleted');
    else toast.error('Delete failed');
  };

  if (loading && jobs.length === 0) return <Loading message="Loading jobs..." />;

  if (jobs.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">No job descriptions yet. Create one to start matching.</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {jobs.map((job) => (
        <JobCard
          key={job.id}
          job={job}
          onEdit={() => onEdit(job)}
          onDelete={() => handleDelete(job.id)}
          onSelect={() => onSelect && onSelect(job)}
        />
      ))}
    </div>
  );
}
