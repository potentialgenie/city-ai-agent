import React, { useState } from 'react';
import { submitIncident } from '../services/api';
import '../App.css'; // Import the CSS

export default function ReportIncidentForm() {
    const [type, setType] = useState('Traffic');
    const [description, setDescription] = useState('');
    const [location, setLocation] = useState('');
    const [file, setFile] = useState(null);
    const [status, setStatus] = useState({ message: '', type: '' });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setStatus({ message: 'Submitting...', type: 'info' });
        const result = await submitIncident({ type, description, location, fileName: file?.name });
        if (result.success) {
            setStatus({ message: result.message, type: 'success' });
            // Clear form
            setType('Traffic');
            setDescription('');
            setLocation('');
            setFile(null);
        } else {
            setStatus({ message: 'Submission failed. Please try again.', type: 'error' });
        }
    };

    return (
        <div className="report-form-container">
            <h1 style={{fontSize: '1.875rem', fontWeight: 'bold', marginBottom: '1.5rem'}}>Report a City Incident</h1>
            <p style={{marginBottom: '2rem', color: '#4a5568'}}>Your report helps create a real-time, accurate picture of the city for everyone.</p>

            {status.message && (
                <div style={{ padding: '1rem', marginBottom: '1rem', borderRadius: '4px', backgroundColor: status.type === 'success' ? '#c6f6d5' : '#fed7d7', color: status.type === 'success' ? '#2f855a' : '#c53030' }}>
                    {status.message}
                </div>
            )}
            
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label htmlFor="type">Incident Type</label>
                    <select id="type" value={type} onChange={e => setType(e.target.value)} className="form-control">
                        <option>Traffic</option>
                        <option>Flood</option>
                        <option>Power Cut</option>
                        <option>Accident</option>
                        <option>Public Event</option>
                    </select>
                </div>
                <div className="form-group">
                    <label htmlFor="location">Location (e.g., "Near Forum Mall, Koramangala")</label>
                    <input type="text" id="location" value={location} onChange={e => setLocation(e.target.value)} required className="form-control"/>
                </div>
                <div className="form-group">
                    <label htmlFor="description">Description</label>
                    <textarea id="description" value={description} onChange={e => setDescription(e.target.value)} rows="4" required className="form-control"></textarea>
                </div>
                <div className="form-group">
                    <label htmlFor="file">Upload Photo/Video (Optional)</label>
                    <input type="file" id="file" onChange={e => setFile(e.target.files[0])} className="form-control"/>
                </div>
                <div>
                    <button type="submit" className="submit-btn">
                        Submit Report
                    </button>
                </div>
            </form>
        </div>
    );
}