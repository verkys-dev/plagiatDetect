console.log("dashboard.js chargé !");

let currentFile = null;

// ========== INITIALISATION ==========
document.addEventListener("DOMContentLoaded", function () {
    initializeApp();
    initializeCharts?.();
    populateRecentActivities?.();
    populateHistoryTable?.();

    const page = localStorage.getItem('currentPage') || 'dashboard';
    showPage(page);

    document.querySelectorAll('.nav-item').forEach(nav => {
        nav.classList.remove('sidebar-active');
        if (nav.dataset.page === page) {
            nav.classList.add('sidebar-active');
        }
    });

    // Chargement initial des stats
    mettreAJourStats();
});

// ========== APPLICATION ==========
function initializeApp() {
    setupNavigation();
    afficherInfosUtilisateur();
}

// ========== NAVIGATION ==========
function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', function (e) {
            e.preventDefault();
            const page = this.dataset.page;
            showPage(page);

            navItems.forEach(nav => nav.classList.remove('sidebar-active'));
            this.classList.add('sidebar-active');
        });
    });
}

function showPage(pageId) {
    const pages = document.querySelectorAll('.page-content');
    pages.forEach(page => page.classList.add('hidden'));

    const targetPage = document.getElementById(pageId + 'Page');
    if (targetPage) {
        targetPage.classList.remove('hidden');
    }

    const titles = {
        dashboard: { title: 'Dashboard', desc: 'Aperçu de votre activité de détection de plagiat' },
        uploads: { title: 'Téléchargement', desc: 'Téléchargez et validez vos documents' },
        analyse: { title: 'Analyse', desc: 'Analyse en cours de votre document' },
        resultats: { title: 'Résultats', desc: 'Résultats détaillés de l\'analyse' },
        historique: { title: 'Historique', desc: 'Historique de toutes vos analyses' },
        admin: { title: 'Administration', desc: 'Panel d\'administration système' },
        users: { title: 'Utilisateurs', desc: 'Liste des utilisateurs enregistrés' }
    };

    if (titles[pageId]) {
        document.getElementById('pageTitle').textContent = titles[pageId].title;
        document.getElementById('pageDescription').textContent = titles[pageId].desc;
    }

    if (pageId === "historique") chargerHistorique();
    if (pageId === "users") chargerUtilisateurs();
     if (pageId === "uploads") setupFileUpload();

    localStorage.setItem('currentPage', pageId);
}

// ========== UTILISATEURS ==========
function chargerUtilisateurs() {
    fetch('/api/users')
        .then(res => res.json())
        .then(data => {
            const liste = document.getElementById('userList');
            liste.innerHTML = '';
            data.forEach(user => {
                const li = document.createElement('li');
                li.className = "p-3 bg-gray-50 rounded-lg";
                li.innerHTML = `
                    <div class="font-medium text-gray-900">${user.nom}</div>
                    <div class="text-sm text-gray-600">${user.email}</div>
                    <div class="text-xs text-gray-400">Inscrit le ${user.date_inscription}</div>
                `;
                liste.appendChild(li);
            });
        });
}

// ========== HISTORIQUE ==========
function chargerHistorique() {
    fetch("/get_historique")
        .then(res => res.json())
        .then(data => {
            const tbody = document.getElementById('historyTable');
            tbody.innerHTML = "";
            data.forEach(item => {
                tbody.innerHTML += `
                    <tr>
                        <td class="px-6 py-4">${item.doc}</td>
                        <td class="px-6 py-4">${item.date}</td>
                        <td class="px-6 py-4">${item.verdict}</td>
                        <td class="px-6 py-4">${item.score}%</td>
                        <td class="px-6 py-4"><button class="text-blue-500">Voir</button></td>
                    </tr>
                `;
            });
        })
        .catch(err => {
            console.error("Erreur lors du chargement de l'historique :", err);
        });
}

function populateHistoryTable() {
    fetch("/get_historique")
        .then(response => response.json())
        .then(data => {
            const tbody = document.getElementById("historyTable");
            tbody.innerHTML = "";
            data.forEach(item => {
                tbody.innerHTML += `
                    <tr>
                        <td class="px-6 py-4">${item.doc}</td>
                        <td class="px-6 py-4">${item.date}</td>
                        <td class="px-6 py-4">${item.verdict}</td>
                        <td class="px-6 py-4">${item.score}%</td>
                        <td class="px-6 py-4">
                            <a href="/static/${item.rapport}" class="text-blue-600 hover:underline" download>
                                Télécharger
                            </a>
                        </td>
                    </tr>
                `;
            });
        });
}

// ========== UPLOAD ==========
function setupFileUpload() {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('fileInput');
    const fileInfo = document.getElementById('fileInfo');
    const fileNameEl = document.getElementById('fileName');
    const fileSizeEl = document.getElementById('fileSize');
    const validationResults = document.getElementById('validationResults');
    const uploadBtn = document.getElementById('uploadBtn');
    const removeFileBtn = document.getElementById('removeFile');

    const MAX_FILE_SIZE_MB = 50;
    const SUPPORTED_TYPES = [
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'text/plain'
    ];

    if (!uploadZone || !fileInput) return;

    uploadZone.addEventListener('click', () => fileInput.click());

    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('drag-over');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('drag-over');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('drag-over');
        const file = e.dataTransfer.files[0];
        if (file) handleFile(file);
    });

    fileInput.addEventListener('change', () => {
        const file = fileInput.files[0];
        if (file) handleFile(file);
    });

    removeFileBtn.addEventListener('click', resetUploadForm);

    uploadBtn.addEventListener('click', () => {
        if (!currentFile) return;

        const formData = new FormData();
        formData.append('file', currentFile);

        uploadBtn.disabled = true;
        uploadBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i> Analyse en cours...';

        fetch('/analyser', {
            method: 'POST',
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            console.log("➡️ Résultat JSON reçu :", data); // ✅ ICI pour suivre le retour

            if (data.success) {
                localStorage.setItem("dernier_resultat", JSON.stringify(data));
                showPage('analyse'); // Aller vers la page d’analyse
                mettreAJourStats();  // Mettre à jour le dashboard
                resetUploadForm();   // Réinitialiser formulaire
            } else {
                alert('Erreur : ' + data.message);
            }
        })
        .catch(err => {
            alert("Erreur lors de l'envoi.");
            console.error(err);
        })
        .finally(() => {
            uploadBtn.disabled = false;
            uploadBtn.innerHTML = '<i class="fas fa-upload mr-2"></i> Procéder à l’analyse';
        });
    });

    function handleFile(file) {
        currentFile = file;
        fileNameEl.textContent = file.name;
        fileSizeEl.textContent = `${(file.size / 1024).toFixed(2)} KB`;

        fileInfo.classList.remove('hidden');
        validationResults.classList.remove('hidden');

        // Simuler la validation
        updateCheckIcon('formatCheck', SUPPORTED_TYPES.includes(file.type));
        updateCheckIcon('sizeCheck', (file.size / (1024 * 1024)) <= MAX_FILE_SIZE_MB);
        updateCheckIcon('contentCheck', true); // Peut être modifié selon analyse réelle
        updateCheckIcon('duplicateCheck', true); // Idem
        uploadBtn.disabled = false;
    }

    function resetUploadForm() {
        currentFile = null;
        fileInput.value = '';
        fileInfo.classList.add('hidden');
        validationResults.classList.add('hidden');
        uploadBtn.disabled = true;
    }

    function updateCheckIcon(id, isValid) {
        const icon = document.getElementById(id);
        if (!icon) return;
        icon.className = isValid
            ? 'fas fa-check-circle text-green-600'
            : 'fas fa-times-circle text-red-600';
    }
}


    

// ========== INFOS UTILISATEUR ==========
function afficherInfosUtilisateur() {
    const user = {
        name: "Jean Dupont",
        role: "admin"
    };

    document.getElementById('userName').textContent = user.name;
    document.getElementById('userRole').textContent = user.role === 'admin' ? 'Administrateur' : 'Utilisateur';

    if (user.role === 'admin') {
        document.getElementById('adminMenu')?.classList.remove('hidden');
    }
}

// ========== STATS ==========
function mettreAJourStats() {
    fetch('/api/statistiques')
        .then(response => response.json())
        .then(data => {
            document.getElementById("totalDocuments").textContent = data.documents_analyses;
            document.getElementById("plagiatCount").textContent = data.plagiats_detectes;
            document.getElementById("cleanCount").textContent = data.documents_propres;
            document.getElementById("successRate").textContent = data.taux_reussite + "%";
        })
        .catch(error => console.error("Erreur mise à jour stats:", error));
}
