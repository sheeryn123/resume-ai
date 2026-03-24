import { Briefcase, Edit, Trash2, GitCompare } from 'lucide-react';
import Badge from '../Common/Badge';

export default function JobCard({ job, onEdit, onDelete, onSelect }) {
  return (
    <div className="card flex items-start gap-4 hover:shadow-md transition-shadow">
      <div className="p-3 bg-indigo-50 rounded-lg">
        <Briefcase className="w-6 h-6 text-indigo-600" />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1">
          <h3 className="font-medium text-gray-900">{job.title}</h3>
          <Badge color={job.is_active ? 'green' : 'gray'}>
            {job.is_active ? 'Active' : 'Inactive'}
          </Badge>
        </div>
        {job.company && <p className="text-sm text-gray-500">{job.company}</p>}
        <p className="text-sm text-gray-600 mt-1 line-clamp-2">{job.description}</p>
        <div className="flex items-center gap-3 mt-2 text-xs text-gray-400">
          {job.experience_level && <span className="capitalize">{job.experience_level}</span>}
          {job.required_skills?.length > 0 && (
            <span>{job.required_skills.length} required skills</span>
          )}
          {job.location && <span>{job.location}</span>}
          {job.remote_policy && <span className="capitalize">{job.remote_policy}</span>}
        </div>
      </div>
      <div className="flex gap-1">
        {onSelect && (
          <button
            onClick={onSelect}
            className="p-2 text-gray-400 hover:text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
            title="Match candidates"
          >
            <GitCompare className="w-4 h-4" />
          </button>
        )}
        <button
          onClick={onEdit}
          className="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
          title="Edit"
        >
          <Edit className="w-4 h-4" />
        </button>
        <button
          onClick={onDelete}
          className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
          title="Delete"
        >
          <Trash2 className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
