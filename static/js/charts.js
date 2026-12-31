// Dashboard Chart.js visualizations
document.addEventListener('DOMContentLoaded', async () => {
  const radarCanvas = document.getElementById('skillsRadarChart');
  const barCanvas = document.getElementById('weeklyBarChart');
  if (!radarCanvas || !barCanvas || typeof Chart === 'undefined') return;

  try {
    const res = await fetch('/api/dashboard-stats');
    if (!res.ok) return;
    const data = await res.json();

    new Chart(radarCanvas, {
      type: 'radar',
      data: {
        labels: data.skills,
        datasets: [
          {
            label: 'Proficiency (%)',
            data: data.skill_scores,
            backgroundColor: 'rgba(6, 182, 212, 0.22)',
            borderColor: '#06b6d4',
            pointBackgroundColor: '#8b5cf6',
            pointBorderColor: '#ffffff',
            borderWidth: 2
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          r: {
            min: 0,
            max: 100,
            ticks: { stepSize: 25, color: '#94a3b8', backdropColor: 'transparent' },
            grid: { color: 'rgba(148, 163, 184, 0.16)' },
            angleLines: { color: 'rgba(148, 163, 184, 0.16)' },
            pointLabels: { color: '#e2e8f0', font: { size: 12, weight: '600' } }
          }
        },
        plugins: {
          legend: { display: false }
        }
      }
    });

    new Chart(barCanvas, {
      type: 'bar',
      data: {
        labels: data.week_labels,
        datasets: [
          {
            label: 'Completion (%)',
            data: data.week_progress,
            backgroundColor: [
              'rgba(139, 92, 246, 0.75)',
              'rgba(59, 130, 246, 0.75)',
              'rgba(6, 182, 212, 0.75)'
            ],
            borderRadius: 8,
            borderWidth: 0
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: {
            min: 0,
            max: 100,
            ticks: { color: '#94a3b8' },
            grid: { color: 'rgba(148, 163, 184, 0.12)' }
          },
          x: {
            ticks: { color: '#e2e8f0' },
            grid: { display: false }
          }
        },
        plugins: {
          legend: { display: false }
        }
      }
    });
  } catch (err) {
    console.error('Failed to load dashboard charts:', err);
  }
});
