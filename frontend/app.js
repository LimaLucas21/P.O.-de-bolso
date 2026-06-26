document.getElementById('submitBtn').addEventListener('click', async () => {
    const demandInput = document.getElementById('demandInput');
    const submitBtn = document.getElementById('submitBtn');
    const btnText = document.querySelector('.btn-text');
    const loader = document.querySelector('.loader');
    const feedbackBox = document.getElementById('feedbackBox');

    const demand = demandInput.value.trim();

    if (!demand) {
        alert("Por favor, descreva a demanda.");
        return;
    }

    // UI Loading State
    submitBtn.disabled = true;
    btnText.textContent = "Processando com IA...";
    loader.style.display = "block";
    feedbackBox.classList.add('hidden');
    feedbackBox.innerHTML = '';

    try {
        // Altere localhost:8000 se o seu backend rodar em outra porta
        const response = await fetch('http://localhost:8000/api/process-demand', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ demand })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Erro desconhecido");
        }

        // Sucesso
        const plan = data.po_plan;
        
        let htmlContent = `
            <h3 class="success-text">🎉 Épico e Tarefas criados com sucesso no ClickUp!</h3>
            <h4>Épico: ${plan.epic_name}</h4>
            <p style="color: var(--text-secondary); margin-bottom: 15px;">${plan.epic_description}</p>
            <ul class="task-list">
        `;

        plan.tasks.forEach(task => {
            htmlContent += `
                <li>
                    <h4>${task.name}</h4>
                    <p>${task.description}</p>
                </li>
            `;
        });

        htmlContent += `</ul>`;
        
        feedbackBox.innerHTML = htmlContent;
        feedbackBox.classList.remove('hidden');
        demandInput.value = ''; // limpa o input

    } catch (error) {
        feedbackBox.innerHTML = `
            <h3 class="error-text">❌ Ocorreu um erro</h3>
            <p>${error.message}</p>
        `;
        feedbackBox.classList.remove('hidden');
    } finally {
        // UI Reset State
        submitBtn.disabled = false;
        btnText.textContent = "Quebrar em Tarefas";
        loader.style.display = "none";
    }
});
