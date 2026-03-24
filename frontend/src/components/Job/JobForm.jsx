import { useState } from 'react';
import Button from '../Common/Button';
import RequirementsBuilder from './RequirementsBuilder';

const defaultWeights = { semantic: 0.25, skills: 0.30, experience: 0.25, education: 0.10, certifications: 0.10 };

export default function JobForm({ initialData, onSubmit, loading }) {
  const [form, setForm] = useState({
    title: initialData?.title || '',
    company: initialData?.company || '',
    description: initialData?.description || '',
    required_skills: initialData?.required_skills || [],
    preferred_skills: initialData?.preferred_skills || [],
    min_experience_years: initialData?.min_experience_years ?? '',
    max_experience_years: initialData?.max_experience_years ?? '',
    experience_level: initialData?.experience_level || '',
    required_education: initialData?.required_education || '',
    preferred_education: initialData?.preferred_education || '',
    required_certifications: initialData?.required_certifications || [],
    responsibilities: initialData?.responsibilities || [],
    location: initialData?.location || '',
    remote_policy: initialData?.remote_policy || '',
    salary_min: initialData?.salary_min ?? '',
    salary_max: initialData?.salary_max ?? '',
    scoring_weights: initialData?.scoring_weights || defaultWeights,
  });

  const handleChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const data = { ...form };
    if (data.min_experience_years === '') data.min_experience_years = null;
    else data.min_experience_years = parseFloat(data.min_experience_years);
    if (data.max_experience_years === '') data.max_experience_years = null;
    else data.max_experience_years = parseFloat(data.max_experience_years);
    if (data.salary_min === '') data.salary_min = null;
    else data.salary_min = parseInt(data.salary_min);
    if (data.salary_max === '') data.salary_max = null;
    else data.salary_max = parseInt(data.salary_max);
    onSubmit(data);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Job Title *</label>
          <input
            type="text"
            value={form.title}
            onChange={(e) => handleChange('title', e.target.value)}
            className="input-field"
            required
            minLength={3}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Company</label>
          <input
            type="text"
            value={form.company}
            onChange={(e) => handleChange('company', e.target.value)}
            className="input-field"
          />
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Description *</label>
        <textarea
          value={form.description}
          onChange={(e) => handleChange('description', e.target.value)}
          className="input-field h-32"
          required
          minLength={20}
        />
      </div>

      <RequirementsBuilder
        label="Required Skills"
        items={form.required_skills}
        onChange={(items) => handleChange('required_skills', items)}
        placeholder="Add skill (e.g., Python)"
      />

      <RequirementsBuilder
        label="Preferred Skills"
        items={form.preferred_skills}
        onChange={(items) => handleChange('preferred_skills', items)}
        placeholder="Add skill"
      />

      <div className="grid grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Min Experience (years)</label>
          <input
            type="number"
            step="0.5"
            min="0"
            value={form.min_experience_years}
            onChange={(e) => handleChange('min_experience_years', e.target.value)}
            className="input-field"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Max Experience (years)</label>
          <input
            type="number"
            step="0.5"
            min="0"
            value={form.max_experience_years}
            onChange={(e) => handleChange('max_experience_years', e.target.value)}
            className="input-field"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Experience Level</label>
          <select
            value={form.experience_level}
            onChange={(e) => handleChange('experience_level', e.target.value)}
            className="input-field"
          >
            <option value="">Any</option>
            <option value="junior">Junior</option>
            <option value="mid">Mid</option>
            <option value="senior">Senior</option>
            <option value="lead">Lead</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Required Education</label>
          <input
            type="text"
            value={form.required_education}
            onChange={(e) => handleChange('required_education', e.target.value)}
            className="input-field"
            placeholder="e.g., Bachelor in Computer Science"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Preferred Education</label>
          <input
            type="text"
            value={form.preferred_education}
            onChange={(e) => handleChange('preferred_education', e.target.value)}
            className="input-field"
          />
        </div>
      </div>

      <RequirementsBuilder
        label="Required Certifications"
        items={form.required_certifications}
        onChange={(items) => handleChange('required_certifications', items)}
        placeholder="Add certification"
      />

      <RequirementsBuilder
        label="Responsibilities"
        items={form.responsibilities}
        onChange={(items) => handleChange('responsibilities', items)}
        placeholder="Add responsibility"
      />

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Location</label>
          <input
            type="text"
            value={form.location}
            onChange={(e) => handleChange('location', e.target.value)}
            className="input-field"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Remote Policy</label>
          <select
            value={form.remote_policy}
            onChange={(e) => handleChange('remote_policy', e.target.value)}
            className="input-field"
          >
            <option value="">Not specified</option>
            <option value="onsite">On-site</option>
            <option value="remote">Remote</option>
            <option value="hybrid">Hybrid</option>
          </select>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Salary Min</label>
          <input
            type="number"
            value={form.salary_min}
            onChange={(e) => handleChange('salary_min', e.target.value)}
            className="input-field"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Salary Max</label>
          <input
            type="number"
            value={form.salary_max}
            onChange={(e) => handleChange('salary_max', e.target.value)}
            className="input-field"
          />
        </div>
      </div>

      <div className="flex justify-end">
        <Button type="submit" loading={loading}>
          {initialData ? 'Update Job' : 'Create Job'}
        </Button>
      </div>
    </form>
  );
}
