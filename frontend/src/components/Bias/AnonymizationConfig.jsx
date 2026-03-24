import { useState } from 'react';
import Button from '../Common/Button';

export default function AnonymizationConfig({ onApply, loading }) {
  const [config, setConfig] = useState({
    remove_name: true,
    remove_email: true,
    remove_phone: true,
    remove_address: true,
    remove_age_indicators: true,
    remove_gender_indicators: true,
    remove_photo: true,
  });

  const toggleField = (field) => {
    setConfig((prev) => ({ ...prev, [field]: !prev[field] }));
  };

  const fields = [
    { key: 'remove_name', label: 'Candidate Name' },
    { key: 'remove_email', label: 'Email Address' },
    { key: 'remove_phone', label: 'Phone Number' },
    { key: 'remove_address', label: 'Physical Address' },
    { key: 'remove_age_indicators', label: 'Age Indicators' },
    { key: 'remove_gender_indicators', label: 'Gender Indicators' },
    { key: 'remove_photo', label: 'Photo/Avatar' },
  ];

  return (
    <div className="space-y-4">
      <h4 className="text-sm font-semibold text-gray-700">Anonymization Settings</h4>
      <p className="text-sm text-gray-500">
        Select which personally identifiable information to remove from resumes.
      </p>
      <div className="space-y-2">
        {fields.map(({ key, label }) => (
          <label key={key} className="flex items-center gap-3 py-1.5 cursor-pointer">
            <input
              type="checkbox"
              checked={config[key]}
              onChange={() => toggleField(key)}
              className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
            />
            <span className="text-sm text-gray-700">{label}</span>
          </label>
        ))}
      </div>
      <Button onClick={() => onApply(config)} loading={loading}>
        Apply Anonymization
      </Button>
    </div>
  );
}
