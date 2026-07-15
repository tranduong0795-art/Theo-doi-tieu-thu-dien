import React, { useState, useRef } from 'react';
import { uploadExcel } from '../api/client';

interface UploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export const UploadModal: React.FC<UploadModalProps> = ({ isOpen, onClose, onSuccess }) => {
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  if (!isOpen) return null;

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const droppedFile = e.dataTransfer.files[0];
      validateAndSetFile(droppedFile);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const validateAndSetFile = (selectedFile: File) => {
    setError(null);
    setSuccessMsg(null);
    if (!selectedFile.name.endsWith('.xlsx') && !selectedFile.name.endsWith('.xls')) {
      setError('Vui lòng chọn file Excel hợp lệ (.xlsx, .xls)');
      setFile(null);
      return;
    }
    setFile(selectedFile);
  };

  const handleUpload = async () => {
    if (!file) return;
    setIsUploading(true);
    setError(null);
    try {
      const res = await uploadExcel(file);
      if (res.success) {
        setSuccessMsg(`Đã cập nhật dữ liệu thành công! 
        Đã nạp ${res.stations_count} trạm, ${res.meter_points_count} đồng hồ và ${res.unique_readings_count} bản ghi.`);
        setTimeout(() => {
          onSuccess();
          onClose();
          setFile(null);
          setSuccessMsg(null);
        }, 2000);
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Có lỗi xảy ra khi nạp dữ liệu.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div style={styles.overlay}>
      <div style={styles.modal}>
        <div style={styles.header}>
          <h2 style={styles.title}>Cập nhật dữ liệu Excel</h2>
          <button style={styles.closeBtn} onClick={onClose} disabled={isUploading}>
            &times;
          </button>
        </div>

        <div style={styles.body}>
          {!isUploading && !successMsg && (
            <div
              style={styles.dropzone}
              onDragOver={handleDragOver}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <div style={styles.uploadIcon}>☁️</div>
              <p style={{ margin: '10px 0', fontSize: '1rem', color: '#8b8ba7' }}>
                Kéo thả file Excel "Tổng hợp" vào đây hoặc <strong>Click để chọn file</strong>
              </p>
              {file && (
                <div style={styles.fileSelected}>
                  📄 {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
                </div>
              )}
              <input
                type="file"
                ref={fileInputRef}
                style={{ display: 'none' }}
                accept=".xlsx,.xls"
                onChange={handleFileChange}
              />
            </div>
          )}

          {isUploading && (
            <div style={styles.loadingContainer}>
              <div style={styles.spinner}></div>
              <p style={{ marginTop: '15px', fontWeight: '500', color: '#10b981' }}>
                Đang xử lý dữ liệu (Có thể mất 10-15s)...
              </p>
            </div>
          )}

          {error && <div style={styles.error}>{error}</div>}
          {successMsg && <div style={styles.success}>{successMsg}</div>}
        </div>

        <div style={styles.footer}>
          <button style={styles.cancelBtn} onClick={onClose} disabled={isUploading}>
            Hủy
          </button>
          <button
            style={{ ...styles.submitBtn, opacity: !file || isUploading ? 0.5 : 1 }}
            onClick={handleUpload}
            disabled={!file || isUploading}
          >
            Bắt đầu nạp dữ liệu
          </button>
        </div>
      </div>
    </div>
  );
};

const styles: Record<string, React.CSSProperties> = {
  overlay: {
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0, 0, 0, 0.7)',
    backdropFilter: 'blur(5px)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 9999,
  },
  modal: {
    backgroundColor: '#1a1a2e',
    borderRadius: '16px',
    width: '500px',
    maxWidth: '90%',
    boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)',
    border: '1px solid #2d2d44',
    overflow: 'hidden',
    animation: 'slideUp 0.3s ease-out forwards',
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: '20px 24px',
    borderBottom: '1px solid #2d2d44',
    backgroundColor: '#151525',
  },
  title: {
    margin: 0,
    fontSize: '1.25rem',
    fontWeight: '600',
    color: '#e2e8f0',
  },
  closeBtn: {
    background: 'none',
    border: 'none',
    color: '#8b8ba7',
    fontSize: '1.5rem',
    cursor: 'pointer',
    padding: '0 8px',
  },
  body: {
    padding: '30px 24px',
  },
  dropzone: {
    border: '2px dashed #3f3f5a',
    borderRadius: '12px',
    padding: '40px 20px',
    textAlign: 'center',
    cursor: 'pointer',
    backgroundColor: 'rgba(255, 255, 255, 0.02)',
    transition: 'all 0.2s',
  },
  uploadIcon: {
    fontSize: '3rem',
    marginBottom: '10px',
  },
  fileSelected: {
    marginTop: '15px',
    padding: '10px',
    backgroundColor: 'rgba(16, 185, 129, 0.1)',
    color: '#10b981',
    borderRadius: '8px',
    fontWeight: '500',
  },
  footer: {
    padding: '16px 24px',
    borderTop: '1px solid #2d2d44',
    display: 'flex',
    justifyContent: 'flex-end',
    gap: '12px',
    backgroundColor: '#151525',
  },
  cancelBtn: {
    padding: '10px 16px',
    backgroundColor: 'transparent',
    border: '1px solid #3f3f5a',
    color: '#e2e8f0',
    borderRadius: '8px',
    cursor: 'pointer',
    fontWeight: '500',
  },
  submitBtn: {
    padding: '10px 20px',
    backgroundColor: '#4f46e5',
    border: 'none',
    color: '#ffffff',
    borderRadius: '8px',
    cursor: 'pointer',
    fontWeight: '600',
    boxShadow: '0 4px 6px -1px rgba(79, 70, 229, 0.3)',
  },
  loadingContainer: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    padding: '40px 0',
  },
  spinner: {
    width: '40px',
    height: '40px',
    border: '4px solid rgba(16, 185, 129, 0.2)',
    borderTopColor: '#10b981',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
  },
  error: {
    marginTop: '20px',
    padding: '12px',
    backgroundColor: 'rgba(239, 68, 68, 0.1)',
    color: '#ef4444',
    borderRadius: '8px',
    textAlign: 'center',
  },
  success: {
    padding: '20px',
    backgroundColor: 'rgba(16, 185, 129, 0.1)',
    color: '#10b981',
    borderRadius: '8px',
    textAlign: 'center',
    lineHeight: '1.5',
    fontWeight: '500',
  },
};

// Add global keyframes via a style tag injection to avoid dealing with separate CSS files
if (typeof document !== 'undefined') {
  const style = document.createElement('style');
  style.innerHTML = `
    @keyframes spin {
      to { transform: rotate(360deg); }
    }
    @keyframes slideUp {
      from { transform: translateY(20px); opacity: 0; }
      to { transform: translateY(0); opacity: 1; }
    }
  `;
  document.head.appendChild(style);
}
