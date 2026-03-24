import Modal from '../Common/Modal';
import ParsedDataView from './ParsedDataView';
import Badge from '../Common/Badge';

export default function ResumeViewer({ resume, isOpen, onClose }) {
  if (!resume) return null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} title={resume.candidate_name || resume.filename} size="xl">
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <InfoItem label="File" value={resume.filename} />
          <InfoItem label="Status" value={<Badge color={resume.status === 'parsed' ? 'green' : 'yellow'}>{resume.status}</Badge>} />
          <InfoItem label="Email" value={resume.candidate_email || 'Not found'} />
          <InfoItem label="Phone" value={resume.candidate_phone || 'Not found'} />
          <InfoItem label="Experience" value={resume.years_of_experience != null ? `${resume.years_of_experience} years` : 'N/A'} />
          <InfoItem label="Level" value={resume.experience_level || 'N/A'} />
        </div>

        {resume.summary && (
          <div>
            <h4 className="text-sm font-medium text-gray-700 mb-1">Summary</h4>
            <p className="text-sm text-gray-600 bg-gray-50 rounded-lg p-3">{resume.summary}</p>
          </div>
        )}

        <ParsedDataView
          skills={resume.skills}
          education={resume.education}
          experience={resume.experience}
          certifications={resume.certifications}
        />
      </div>
    </Modal>
  );
}

function InfoItem({ label, value }) {
  return (
    <div>
      <span className="text-xs text-gray-500 uppercase tracking-wider">{label}</span>
      <div className="mt-0.5 text-sm text-gray-900">{value}</div>
    </div>
  );
}
