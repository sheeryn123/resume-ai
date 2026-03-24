import { FileText, Trash2, RefreshCw, Eye } from 'lucide-react';
import { StatusBadge } from '../Common/Badge';

export default function ResumeCard({ resume, onView, onDelete, onReparse }) {
  return (
    <div className="card flex items-start gap-4 hover:shadow-md transition-shadow">
      <div className="p-3 bg-primary-50 rounded-lg">
        <FileText className="w-6 h-6 text-primary-600" />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1">
          <h3 className="font-medium text-gray-900 truncate">
            {resume.candidate_name || resume.filename}
          </h3>
          <StatusBadge status={resume.status} />
        </div>
        {resume.candidate_email && (
          <p className="text-sm text-gray-500">{resume.candidate_email}</p>
        )}
        <div className="flex items-center gap-3 mt-2 text-xs text-gray-400">
          <span>{resume.file_type?.toUpperCase()}</span>
          {resume.years_of_experience != null && (
            <span>{resume.years_of_experience} years exp</span>
          )}
          {resume.experience_level && <span className="capitalize">{resume.experience_level}</span>}
          {resume.skills?.length > 0 && <span>{resume.skills.length} skills</span>}
        </div>
      </div>
      <div className="flex gap-1">
        <button
          onClick={() => onView(resume)}
          className="p-2 text-gray-400 hover:text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
          title="View details"
        >
          <Eye className="w-4 h-4" />
        </button>
        <button
          onClick={() => onReparse(resume.id)}
          className="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
          title="Re-parse"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
        <button
          onClick={() => onDelete(resume.id)}
          className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
          title="Delete"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
