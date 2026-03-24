import { useState } from 'react';
import ResumeUpload from '../components/Resume/ResumeUpload';
import ResumeList from '../components/Resume/ResumeList';
import ResumeViewer from '../components/Resume/ResumeViewer';

export default function ResumesPage() {
  const [selectedResume, setSelectedResume] = useState(null);

  return (
    <div>
      <h1 className="page-title mb-6">Resumes</h1>

      <div className="card mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Upload Resumes</h2>
        <ResumeUpload />
      </div>

      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">All Resumes</h2>
        <ResumeList onViewResume={setSelectedResume} />
      </div>

      <ResumeViewer
        resume={selectedResume}
        isOpen={!!selectedResume}
        onClose={() => setSelectedResume(null)}
      />
    </div>
  );
}
