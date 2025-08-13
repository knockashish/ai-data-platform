// src/services/api.ts
import { 
  FileData, 
  HeaderConfig, 
  TableSchema, 
  UserSchema, 
  HeaderConfirmResponse,
  SchemaFinalizeResponse 
} from '../types';

const API_BASE_URL = 'http://localhost:8000/api';

class ApiError extends Error {
  constructor(message: string, public status?: number) {
    super(message);
    this.name = 'ApiError';
  }
}

const handleApiResponse = async (response: Response) => {
  if (!response.ok) {
    let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
    
    try {
      const errorData = await response.json();
      if (errorData.detail) {
        errorMessage = typeof errorData.detail === 'string' 
          ? errorData.detail 
          : JSON.stringify(errorData.detail);
      }
    } catch {
      // Use default error message if JSON parsing fails
    }
    
    throw new ApiError(errorMessage, response.status);
  }
  
  return response.json();
};

export const uploadCSV = async (file: File): Promise<FileData> => {
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch(`${API_BASE_URL}/upload-csv`, {
      method: 'POST',
      body: formData,
    });

    return await handleApiResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to upload file. Please check if the backend server is running.');
  }
};

export const confirmHeaders = async (
  fileId: string, 
  headerConfig: HeaderConfig
): Promise<HeaderConfirmResponse> => {
  try {
    const response = await fetch(`${API_BASE_URL}/confirm-headers/${fileId}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(headerConfig),
    });

    const result = await handleApiResponse(response);
    
    // FIXED: Backend uses 'schema' field name, so no transformation needed
    return result;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to confirm headers.');
  }
};

export const finalizeSchema = async (
  fileId: string, 
  userSchema: UserSchema
): Promise<SchemaFinalizeResponse> => {
  try {
    const response = await fetch(`${API_BASE_URL}/finalize-schema/${fileId}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userSchema),
    });

    const result = await handleApiResponse(response);
    
    // FIXED: Backend uses 'schema' field name, so no transformation needed
    return result;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to finalize schema.');
  }
};

export const getFileStatus = async (fileId: string) => {
  try {
    const response = await fetch(`${API_BASE_URL}/file-status/${fileId}`);
    return await handleApiResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to get file status.');
  }
};

export const cleanupFile = async (fileId: string): Promise<void> => {
  try {
    const response = await fetch(`${API_BASE_URL}/cleanup/${fileId}`, {
      method: 'DELETE',
    });

    await handleApiResponse(response);
  } catch (error) {
    // Cleanup errors are not critical, just log them
    console.warn('Failed to cleanup file:', error);
  }
};

export const healthCheck = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/health`);
    return await handleApiResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Cannot connect to backend server.');
  }
};