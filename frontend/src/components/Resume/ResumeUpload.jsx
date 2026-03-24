import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, Archive } from 'lucide-react';
import { useResumeStore } from '../../stores/resumeStore';
import Button from '../Common/Button';
import toast from 'react-hot-toast';

export default function ResumeUpload({ onUploaded }) {
  const { uploadResume, uploadBulk, uploading } = useResumeStore();
  const [uploadType, setUploadType] = useState('single');

  const onDrop = useCallback(
    async (acceptedFiles) => {
      for (const file of acceptedFiles) {
        if (uploadType === 'single') {
          const result = await uploadResume(file);
          if (result) {
            toast.success(`Uploaded and parsed: ${file.name}`);
            if (onUploaded) onUploaded(result);
          } else {
            toast.error(`Failed to upload ${file.name}`);
          }
        } else {
          const result = await uploadBulk(file);
          if (result) {
            toast.success(`Uploaded ${result.uploaded} resumes`);
            if (onUploaded) onUploaded(result);
          } else {
            toast.error('Bulk upload failed');
          }
        }
      }
    },
    [uploadResume, uploadBulk, uploadType, onUploaded]
  );

  const accept =
    uploadType === 'single'
      ? {
          'application/pdf': ['.pdf'],
          'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
        }
      : { 'application/zip': ['.zip'] };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept,
    multiple: uploadType === 'single',
    disabled: uploading,
  });

  return (
    <div className="space-y-4">
      <div className="flex gap-2">
        <button
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
            uploadType === 'single'
              ? 'bg-primary-100 text-primary-700'
              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
          onClick={() => setUploadType('single')}
        >
          <FileText className="w-4 h-4 inline mr-1.5" />
          Single Upload
        </button>
        <button
          className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
            uploadType === 'bulk'
              ? 'bg-primary-100 text-primary-700'
              : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
          }`}
          onClick={() => setUploadType('bulk')}
        >
          <Archive className="w-4 h-4 inline mr-1.5" />
          Bulk Upload (ZIP)
        </button>
      </div>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? 'border-primary-400 bg-primary-50'
            : 'border-gray-300 hover:border-primary-300 hover:bg-gray-50'
        } ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}
      >
        <input {...getInputProps()} />
        <Upload className="w-10 h-10 text-gray-400 mx-auto mb-3" />
        {isDragActive ? (
          <p className="text-primary-600 font-medium">Drop files here</p>
        ) : (
          <>
            <p className="text-gray-700 font-medium">
              {uploadType === 'single'
                ? 'Drag & drop resumes here, or click to browse'
                : 'Drag & drop a ZIP file, or click to browse'}
            </p>
            <p className="text-sm text-gray-500 mt-1">
              {uploadType === 'single' ? 'Supports PDF and DOCX' : 'ZIP containing PDF/DOCX files'}
            </p>
          </>
        )}
      </div>
    </div>
  );
}
