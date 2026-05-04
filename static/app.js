document.addEventListener('DOMContentLoaded', () => {
    // Initial fetch
    fetchAllData();
    
    // Set up polling (every 30 seconds)
    setInterval(fetchAllData, 30000);
});

function fetchAllData() {
    fetchAlertSummary();
    fetchAvgVitals();
    fetchTopDiagnoses();
    fetchDoctorWorkload();
    fetchAuditLogs();
}

async function fetchAlertSummary() {
    const container = document.getElementById('alert-summary-content');
    container.innerHTML = '<div class="loader"></div>';
    
    try {
        const response = await fetch('/analytics/alert-summary');
        const data = await response.json();
        
        if (data.length === 0) {
            container.innerHTML = '<div class="empty-state">No alert data available</div>';
            return;
        }

        let html = '<div class="alert-grid">';
        data.forEach(patient => {
            const isHigh = patient.alert_rate_percentage > 20;
            html += `
                <div class="alert-card">
                    <h3>Patient ${patient._id}</h3>
                    <div class="value ${isHigh ? 'high' : ''}">${patient.alert_rate_percentage.toFixed(1)}%</div>
                    <div class="data-sub">${patient.alert_readings} / ${patient.total_readings} Alert Readings</div>
                </div>
            `;
        });
        html += '</div>';
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error fetching alert summary:', error);
        container.innerHTML = '<div class="empty-state">Error loading data</div>';
    }
}

async function fetchAvgVitals() {
    const container = document.getElementById('avg-vitals-content');
    container.innerHTML = '<div class="loader"></div>';
    
    try {
        const response = await fetch('/analytics/avg-vitals');
        const data = await response.json();
        
        if (data.length === 0) {
            container.innerHTML = '<div class="empty-state">No vitals recorded in last 24h</div>';
            return;
        }

        let html = '<div class="data-list">';
        data.forEach(patient => {
            html += `
                <div class="data-item">
                    <div>
                        <div class="data-label">Patient ${patient._id}</div>
                        <div class="data-sub">${patient.total_readings} total readings</div>
                    </div>
                    <div style="text-align: right;">
                        <div class="data-value">${Math.round(patient.avg_heart_rate)} bpm</div>
                        <div class="data-sub">Max: ${patient.max_heart_rate} bpm</div>
                    </div>
                </div>
            `;
        });
        html += '</div>';
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error fetching average vitals:', error);
        container.innerHTML = '<div class="empty-state">Error loading data</div>';
    }
}

async function fetchTopDiagnoses() {
    const container = document.getElementById('top-diagnoses-content');
    container.innerHTML = '<div class="loader"></div>';
    
    try {
        const response = await fetch('/analytics/top-diagnoses');
        const data = await response.json();
        
        if (data.length === 0) {
            container.innerHTML = '<div class="empty-state">No diagnoses recorded</div>';
            return;
        }

        let html = '<div class="data-list">';
        data.forEach((diagnosis, index) => {
            html += `
                <div class="data-item">
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <span style="color: var(--text-muted); font-weight: 700;">#${index + 1}</span>
                        <div class="data-label">${diagnosis._id}</div>
                    </div>
                    <div class="badge ${diagnosis.count > 2 ? 'danger' : 'success'}">
                        ${diagnosis.count} cases
                    </div>
                </div>
            `;
        });
        html += '</div>';
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error fetching diagnoses:', error);
        container.innerHTML = '<div class="empty-state">Error loading data</div>';
    }
}

async function fetchDoctorWorkload() {
    const container = document.getElementById('doctor-workload-content');
    container.innerHTML = '<div class="loader"></div>';
    
    try {
        const response = await fetch('/analytics/doctor-workload');
        const data = await response.json();
        
        if (data.length === 0) {
            container.innerHTML = '<div class="empty-state">No doctor records found</div>';
            return;
        }

        let html = '<div class="data-list">';
        data.forEach(doc => {
            html += `
                <div class="data-item">
                    <div>
                        <div class="data-label">Doctor ${doc._id}</div>
                        <div class="data-sub">${doc.total_visits} Total Visits</div>
                    </div>
                    <div style="text-align: right;">
                        <div class="data-value">${doc.total_medicines}</div>
                        <div class="data-sub">Meds Prescribed</div>
                    </div>
                </div>
            `;
        });
        html += '</div>';
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error fetching doctor workload:', error);
        container.innerHTML = '<div class="empty-state">Error loading data</div>';
    }
}

// Live Audit Logs
async function fetchAuditLogs() {
    const container = document.getElementById('audit-logs-content');
    
    try {
        const response = await fetch('/logs/');
        const data = await response.json();
        
        if (data.length === 0) {
            container.innerHTML = '<div class="empty-state">No activity logs found</div>';
            return;
        }

        // Limit to top 20 for display
        const recentLogs = data.slice(0, 20);
        
        let html = '';
        recentLogs.forEach(log => {
            const isCreate = log.action === 'CREATE';
            const iconClass = isCreate ? 'create' : 'read';
            const iconName = isCreate ? 'ri-add-circle-fill' : 'ri-eye-fill';
            const date = new Date(log.timestamp).toLocaleString();
            
            html += `
                <div class="audit-item">
                    <div class="audit-icon ${iconClass}">
                        <i class="${iconName}"></i>
                    </div>
                    <div class="audit-details">
                        <div><strong>${log.user_id}</strong> ${log.action} a record in <strong>${log.collection_accessed}</strong></div>
                        <div class="audit-time">${date}</div>
                    </div>
                </div>
            `;
        });
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error fetching logs:', error);
        container.innerHTML = '<div class="empty-state">Error loading logs</div>';
    }
}

// Full Text Search Logic
async function handleSearch(event) {
    if (event.key === 'Enter') {
        const query = event.target.value;
        if (!query.trim()) return;
        
        event.target.value = ''; // clear input
        openModal('searchModal');
        const container = document.getElementById('search-results-content');
        container.innerHTML = '<div class="loader"></div>';
        
        try {
            const response = await fetch(`/notes/search?q=${encodeURIComponent(query)}`);
            const data = await response.json();
            
            if (data.length === 0) {
                container.innerHTML = '<div class="empty-state">No results found for "'+query+'"</div>';
                return;
            }
            
            let html = `<h3>Found ${data.length} results for "${query}"</h3><br>`;
            data.forEach(note => {
                const date = new Date(note.visit_date).toLocaleDateString();
                html += `
                    <div class="search-card">
                        <h4>Patient: ${note.patient_id} <span style="float:right; font-size: 0.8rem; color: #94a3b8;">${date}</span></h4>
                        <div style="margin-bottom: 8px;"><strong>Diagnosis:</strong> ${note.diagnosis}</div>
                        <div style="color: #cbd5e1; font-size: 0.95rem;">${note.notes}</div>
                        <div style="margin-top: 10px; font-size: 0.85rem; color: #10b981;">
                            <i class="ri-medicine-bottle-line"></i> ${note.prescription ? note.prescription.length : 0} Medicines Prescribed
                        </div>
                    </div>
                `;
            });
            container.innerHTML = html;
        } catch(error) {
            console.error('Search error:', error);
            container.innerHTML = '<div class="empty-state">Error performing search</div>';
        }
    }
}

// Modal and Form Logic
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    modal.style.display = 'flex';
    // Small delay to allow display block to apply before changing opacity for transition
    setTimeout(() => {
        modal.classList.add('show');
    }, 10);
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    modal.classList.remove('show');
    setTimeout(() => {
        modal.style.display = 'none';
    }, 300);
}

async function submitVitals(event) {
    event.preventDefault(); // Prevent page reload
    
    // Construct the data payload
    const payload = {
        patient_id: document.getElementById('patient_id').value,
        recorded_by: document.getElementById('recorded_by').value,
        vitals: {
            heart_rate: parseInt(document.getElementById('heart_rate').value),
            spo2: parseInt(document.getElementById('spo2').value),
            blood_pressure: {
                systolic: parseInt(document.getElementById('sys_bp').value),
                diastolic: parseInt(document.getElementById('dia_bp').value)
            },
            temperature: parseFloat(document.getElementById('temperature').value)
        }
    };
    
    try {
        const response = await fetch('/vitals/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        
        if (response.ok) {
            // Close modal and reset form
            closeModal('vitalsModal');
            document.getElementById('vitalsForm').reset();
            
            // Refresh dashboard data instantly to show the new data point!
            fetchAllData();
            
            // Optional: You could show a success toast here
            alert('Vitals successfully recorded!');
        } else {
            alert('Failed to save vitals.');
        }
    } catch (error) {
        console.error('Error saving vitals:', error);
        alert('An error occurred while saving.');
    }
}
