import Badge from '../Common/Badge';

export default function ParsedDataView({ skills, education, experience, certifications }) {
  return (
    <div className="space-y-5">
      {skills?.length > 0 && (
        <Section title="Skills">
          <div className="flex flex-wrap gap-2">
            {skills.map((skill, i) => (
              <Badge key={i} color="blue">
                {typeof skill === 'string' ? skill : skill.name}
              </Badge>
            ))}
          </div>
        </Section>
      )}

      {experience?.length > 0 && (
        <Section title="Experience">
          <div className="space-y-3">
            {experience.map((exp, i) => (
              <div key={i} className="bg-gray-50 rounded-lg p-3">
                <div className="flex items-start justify-between">
                  <div>
                    <p className="font-medium text-gray-900 text-sm">
                      {exp.title || 'Position'}
                    </p>
                    {exp.company && (
                      <p className="text-sm text-gray-600">{exp.company}</p>
                    )}
                  </div>
                  <div className="text-xs text-gray-500 text-right">
                    {exp.start_date && (
                      <span>
                        {exp.start_date} - {exp.end_date || 'Present'}
                      </span>
                    )}
                    {exp.duration_months && (
                      <p>{Math.round(exp.duration_months / 12 * 10) / 10} years</p>
                    )}
                  </div>
                </div>
                {exp.description && (
                  <p className="text-xs text-gray-500 mt-2 line-clamp-3">{exp.description}</p>
                )}
              </div>
            ))}
          </div>
        </Section>
      )}

      {education?.length > 0 && (
        <Section title="Education">
          <div className="space-y-2">
            {education.map((edu, i) => (
              <div key={i} className="bg-gray-50 rounded-lg p-3">
                <p className="font-medium text-gray-900 text-sm">{edu.degree || 'Degree'}</p>
                {edu.institution && <p className="text-sm text-gray-600">{edu.institution}</p>}
                {edu.field && <p className="text-xs text-gray-500">{edu.field}</p>}
                {edu.gpa && <p className="text-xs text-gray-500">GPA: {edu.gpa}</p>}
              </div>
            ))}
          </div>
        </Section>
      )}

      {certifications?.length > 0 && (
        <Section title="Certifications">
          <div className="flex flex-wrap gap-2">
            {certifications.map((cert, i) => (
              <Badge key={i} color="purple">
                {typeof cert === 'string' ? cert : cert.name}
              </Badge>
            ))}
          </div>
        </Section>
      )}
    </div>
  );
}

function Section({ title, children }) {
  return (
    <div>
      <h4 className="text-sm font-semibold text-gray-700 mb-2">{title}</h4>
      {children}
    </div>
  );
}
