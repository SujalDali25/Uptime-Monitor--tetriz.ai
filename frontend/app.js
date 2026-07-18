let urlsState = [];

const urlTableBody = document.getElementById('url-table-body');
const addUrlForm = document.getElementById('add-url-form');
const urlInput = document.getElementById('url-input');
const formError = document.getElementById('form-error');
const globalError = document.getElementById('global-error');
const lastUpdated = document.getElementById('last-updated');

async function fetchUrls() {
    try {
        const response = await fetch('/api/urls');
        if (!response.ok) {
            throw new Error(`Server returned status ${response.status}`);
        }
        const data = await response.json();
        urlsState = data;
        globalError.classList.add('hidden');
        renderUrlList();
        const now = new Date();
        lastUpdated.textContent = `Last synced: ${now.toLocaleTimeString()}`;
    } catch (err) {
        console.error('Failed to fetch URLs:', err);
        globalError.textContent = 'Unable to reach server. Displaying cached data.';
        globalError.classList.remove('hidden');
    }
}

async function addUrl(url) {
    formError.classList.add('hidden');
    try {
        const response = await fetch('/api/urls', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url: url })
        });

        if (response.status === 409) {
            throw new Error('This URL is already registered.');
        }

        if (!response.ok) {
            const errData = await response.json().catch(() => ({}));
            throw new Error(errData.detail || 'Failed to add URL.');
        }

        urlInput.value = '';
        await fetchUrls();
    } catch (err) {
        formError.textContent = err.message;
        formError.classList.remove('hidden');
    }
}

async function deleteUrl(id) {
    try {
        const response = await fetch(`/api/urls/${id}`, {
            method: 'DELETE'
        });
        if (!response.ok) {
            throw new Error('Failed to delete URL.');
        }
        await fetchUrls();
    } catch (err) {
        alert(err.message);
    }
}

function renderUrlList() {
    if (urlsState.length === 0) {
        urlTableBody.innerHTML = `
            <tr>
                <td colspan="5" class="text-center loading-text">No URLs currently monitored. Add one above!</td>
            </tr>
        `;
        return;
    }

    urlTableBody.innerHTML = urlsState.map(item => {
        let statusBadge = '<span class="badge badge-pending">PENDING</span>';
        let responseTime = '—';
        let lastChecked = 'Never';

        if (item.is_up === true) {
            statusBadge = '<span class="badge badge-up">UP</span>';
        } else if (item.is_up === false) {
            statusBadge = '<span class="badge badge-down">DOWN</span>';
        }

        if (item.response_time_ms !== null && item.response_time_ms !== undefined) {
            responseTime = `${item.response_time_ms} ms`;
        }

        if (item.last_checked) {
            lastChecked = new Date(item.last_checked).toLocaleString();
        }

        return `
            <tr>
                <td><strong>${escapeHtml(item.url)}</strong></td>
                <td>${statusBadge}</td>
                <td>${responseTime}</td>
                <td>${lastChecked}</td>
                <td>
                    <button class="delete-btn" onclick="deleteUrl(${item.id})">Delete</button>
                </td>
            </tr>
        `;
    }).join('');
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.innerText = text;
    return div.innerHTML;
}

addUrlForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const url = urlInput.value.trim();
    if (url) {
        addUrl(url);
    }
});

// Initial fetch
fetchUrls();

// Poll every 10 seconds
setInterval(fetchUrls, 10000);
