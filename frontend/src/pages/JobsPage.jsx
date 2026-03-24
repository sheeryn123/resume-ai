import { useState } from 'react';
import { useJobStore } from '../stores/jobStore';
import JobList from '../components/Job/JobList';
import JobForm from '../components/Job/JobForm';
import Modal from '../components/Common/Modal';
import Button from '../components/Common/Button';
import toast from 'react-hot-toast';

export default function JobsPage() {
  const [showForm, setShowForm] = useState(false);
  const [editingJob, setEditingJob] = useState(null);
  const { createJob, updateJob, loading } = useJobStore();

  const handleCreate = async (data) => {
    const result = await createJob(data);
    if (result) {
      toast.success('Job created successfully');
      setShowForm(false);
    } else {
      toast.error('Failed to create job');
    }
  };

  const handleUpdate = async (data) => {
    const result = await updateJob(editingJob.id, data);
    if (result) {
      toast.success('Job updated successfully');
      setEditingJob(null);
    } else {
      toast.error('Failed to update job');
    }
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="page-title">Job Descriptions</h1>
        <Button onClick={() => setShowForm(true)}>Create Job</Button>
      </div>

      <div className="card">
        <JobList onEdit={(job) => setEditingJob(job)} />
      </div>

      <Modal
        isOpen={showForm}
        onClose={() => setShowForm(false)}
        title="Create Job Description"
        size="xl"
      >
        <JobForm onSubmit={handleCreate} loading={loading} />
      </Modal>

      <Modal
        isOpen={!!editingJob}
        onClose={() => setEditingJob(null)}
        title="Edit Job Description"
        size="xl"
      >
        {editingJob && (
          <JobForm initialData={editingJob} onSubmit={handleUpdate} loading={loading} />
        )}
      </Modal>
    </div>
  );
}
