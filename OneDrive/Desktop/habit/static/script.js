function toggleDone(habitId) {
    fetch(`/api/mark_done/${habitId}`, { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            const statusSpan = document.getElementById(`status-${habitId}`);
            const button = document.getElementById(`btn-${habitId}`);
            if (data.completed) {
                statusSpan.className = 'text-success';
                statusSpan.textContent = 'Completed';
                button.className = 'btn btn-sm ms-2 btn-success';
                button.textContent = 'Mark Incomplete';
            } else {
                statusSpan.className = 'text-danger';
                statusSpan.textContent = 'Not Completed';
                button.className = 'btn btn-sm ms-2 btn-danger';
                button.textContent = 'Mark Done';
            }
            // Reload to update scores and streaks
            location.reload();
        })
        .catch(error => console.error('Error:', error));
}