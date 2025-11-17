/**
 * Planning Poker - Game Logic
 */

class PlanningPokerGame {
  constructor() {
    this.gameId = null;
    this.playerPseudo = null;
    this.selectedCard = null;
    this.gameState = null;
    this.pollInterval = null;

    this.initEventListeners();
  }

  initEventListeners() {
    // Upload backlog
    document
      .getElementById("upload-backlog-form")
      ?.addEventListener("submit", (e) => {
        e.preventDefault();
        this.uploadBacklogFile();
      });

    // Manual entry
    document
      .getElementById("manual-entry-btn")
      ?.addEventListener("click", () => {
        this.toggleManualEntry();
      });

    document
      .getElementById("add-feature-btn")
      ?.addEventListener("click", () => {
        this.addFeatureInput();
      });

    document
      .getElementById("submit-manual-backlog")
      ?.addEventListener("click", () => {
        this.submitManualBacklog();
      });

    // Voting cards
    document.querySelectorAll(".card-btn").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        this.selectCard(e.target);
      });
    });

    // Process round
    document
      .getElementById("process-round-btn")
      ?.addEventListener("click", () => {
        this.processRound();
      });

    // Modal buttons
    document
      .getElementById("close-result-btn")
      ?.addEventListener("click", () => {
        this.closeResultModal();
      });

    document
      .getElementById("view-results-btn")
      ?.addEventListener("click", () => {
        this.viewResults();
      });

    document
      .getElementById("export-results-btn")
      ?.addEventListener("click", () => {
        this.exportResults();
      });

    document.getElementById("new-game-btn")?.addEventListener("click", () => {
      this.newGame();
    });

    document.getElementById("revote-btn")?.addEventListener("click", () => {
      this.revote();
    });

    document
      .getElementById("force-estimate-btn")
      ?.addEventListener("click", () => {
        this.forceEstimate();
      });

    document
      .getElementById("skip-feature-btn")
      ?.addEventListener("click", () => {
        this.skipFeature();
      });
  }

  toggleManualEntry() {
    const form = document.getElementById("manual-entry-form");
    form.classList.toggle("hidden");
  }

  addFeatureInput() {
    const featuresList = document.getElementById("features-list");
    const newInput = document.createElement("div");
    newInput.className = "feature-input";
    newInput.innerHTML = `
            <input type="text" placeholder="Nom de la fonctionnalité" class="feature-name" required>
            <textarea placeholder="Description (optionnel)" class="feature-description"></textarea>
        `;
    featuresList.appendChild(newInput);
  }

  submitManualBacklog() {
    const features = [];
    document.querySelectorAll(".feature-input").forEach((input) => {
      const name = input.querySelector(".feature-name").value;
      const description = input.querySelector(".feature-description").value;

      if (name.trim()) {
        features.push({
          name: name.trim(),
          description: description.trim(),
        });
      }
    });

    if (features.length === 0) {
      alert("Veuillez ajouter au moins une fonctionnalité");
      return;
    }

    this.loadBacklog(features);
  }

  uploadBacklogFile() {
    const fileInput = document.getElementById("backlog-file");
    const file = fileInput.files[0];

    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const data = JSON.parse(e.target.result);
        if (data.features && Array.isArray(data.features)) {
          this.loadBacklog(data.features);
        } else {
          alert('Format JSON invalide. Attendu: { "features": [...] }');
        }
      } catch (err) {
        alert("Erreur lors de la lecture du fichier JSON");
      }
    };
    reader.readAsText(file);
  }

  loadBacklog(features) {
    this.showWaiting("Chargement du backlog...");

    fetch(`/load-backlog`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        game_id: this.gameId,
        features: features,
      }),
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          this.hideWaiting();
          this.startGame();
        } else {
          alert("Erreur: " + data.error);
          this.hideWaiting();
        }
      })
      .catch((err) => {
        console.error("Erreur:", err);
        alert("Erreur lors du chargement du backlog");
        this.hideWaiting();
      });
  }

  startGame() {
    document.getElementById("backlog-upload-section").classList.add("hidden");
    document.getElementById("game-section").classList.remove("hidden");

    this.pollGameState();
    this.pollInterval = setInterval(() => this.pollGameState(), 1000);
  }

  pollGameState() {
    fetch(`/api/game/${this.gameId}/state`)
      .then((res) => res.json())
      .then((data) => {
        this.gameState = data;
        this.updateGameUI();
      })
      .catch((err) => console.error("Erreur poll:", err));
  }

  updateGameUI() {
    if (!this.gameState) return;

    // Update progress
    const { validated, total } = this.gameState.progress;
    document.getElementById(
      "progress-text"
    ).textContent = `${validated} / ${total} validées`;
    document.getElementById(
      "progress-fill"
    ).style.width = `${this.gameState.progress.percentage}%`;
    document.getElementById(
      "round-text"
    ).textContent = `Tour ${this.gameState.current_round}`;

    // Update feature display
    if (this.gameState.current_feature) {
      document.getElementById("feature-name").textContent =
        this.gameState.current_feature.name;
      document.getElementById("feature-description").textContent =
        this.gameState.current_feature.description || "-";
    }

    // Update players
    this.updatePlayersDisplay();

    // Update button state
    const processBtn = document.getElementById("process-round-btn");
    if (this.gameState.all_ready && this.selectedCard !== null) {
      processBtn.disabled = false;
      processBtn.textContent = "Traiter le vote";
    } else {
      processBtn.disabled = true;
      processBtn.textContent = "En attente des autres joueurs...";
    }

    // Check game over
    if (this.gameState.game_over) {
      this.showGameOver();
    }
  }

  updatePlayersDisplay() {
    const grid = document.getElementById("players-grid");
    grid.innerHTML = "";

    this.gameState.players.forEach((player) => {
      const playerCard = document.createElement("div");
      playerCard.className = "player-card";

      if (player.has_voted) {
        playerCard.classList.add("voted");
      }

      playerCard.innerHTML = `
                <div class="player-name">👤 ${player.pseudo}</div>
                <div class="player-vote">${player.has_voted ? "✓" : "..."}</div>
                <div class="player-status">${
                  player.has_voted ? "Voté" : "En attente"
                }</div>
            `;

      grid.appendChild(playerCard);
    });
  }

  selectCard(btn) {
    // Remove previous selection
    document
      .querySelectorAll(".card-btn")
      .forEach((b) => b.classList.remove("selected"));

    // Add selection
    btn.classList.add("selected");
    this.selectedCard = parseInt(btn.dataset.value);

    // Register vote
    this.submitVote(this.selectedCard);
  }

  submitVote(cardValue) {
    fetch(`/api/game/${this.gameId}/vote`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        pseudo: this.playerPseudo,
        card_value: cardValue,
      }),
    })
      .then((res) => res.json())
      .then((data) => {
        console.log("Vote enregistré:", data);
      })
      .catch((err) => console.error("Erreur vote:", err));
  }

  processRound() {
    fetch(`/api/game/${this.gameId}/process-round`, {
      method: "POST",
    })
      .then((res) => res.json())
      .then((data) => {
        this.handleRoundResult(data);
      })
      .catch((err) => console.error("Erreur processus:", err));
  }

  handleRoundResult(result) {
    if (result.coffee_break) {
      this.showCoffeeBreak();
    } else if (result.validated) {
      this.showRoundResult(result);
    } else {
      this.showNoConsensus(result);
    }
  }

  showRoundResult(result) {
    const modal = document.getElementById("round-result-modal");
    const content = document.getElementById("result-content");

    content.innerHTML = `
            <div class="vote-breakdown">
                <strong>Résultat:</strong> ${result.difficulty} points
            </div>
            <div class="vote-breakdown">
                <strong>Votes:</strong> ${result.votes.join(", ")}
            </div>
            <p>La fonctionnalité a été validée avec ${
              result.difficulty
            } points.</p>
        `;

    modal.classList.remove("hidden");
    modal.classList.add("show");

    // Reset card selection for next round
    this.selectedCard = null;
    document
      .querySelectorAll(".card-btn")
      .forEach((btn) => btn.classList.remove("selected"));
  }

  closeResultModal() {
    document.getElementById("round-result-modal").classList.add("hidden");
    this.pollGameState();
  }

  showNoConsensus(result) {
    const modal = document.getElementById("no-consensus-modal");
    const content = document.getElementById("consensus-content");

    content.innerHTML = `
            <p>Les votes divergent trop. Veuillez revoter ou forcer l'estimation.</p>
            <div class="vote-breakdown">
                Votes: ${result.votes.join(", ")}
            </div>
        `;

    modal.classList.remove("hidden");
    modal.classList.add("show");
  }

  revote() {
    document.getElementById("no-consensus-modal").classList.add("hidden");
    this.selectedCard = null;
    document
      .querySelectorAll(".card-btn")
      .forEach((btn) => btn.classList.remove("selected"));
  }

  forceEstimate() {
    // Implementation based on strategy
    this.processRound();
  }

  skipFeature() {
    // Skip to next feature
    this.processRound();
  }

  showCoffeeBreak() {
    clearInterval(this.pollInterval);
    document.getElementById("coffee-modal").classList.remove("hidden");
    document.getElementById("coffee-modal").classList.add("show");
  }

  showGameOver() {
    clearInterval(this.pollInterval);

    const modal = document.getElementById("game-over-modal");
    const totalEstimated = this.gameState.players.length; // Placeholder

    document.getElementById("game-duration").textContent = "~2 heures";
    document.getElementById("total-estimated").textContent =
      totalEstimated + " points";
    document.getElementById("consensus-rate").textContent = "85%";

    modal.classList.remove("hidden");
    modal.classList.add("show");
  }

  viewResults() {
    window.location.href = `/results/${this.gameId}`;
  }

  exportResults() {
    fetch(`/api/game/${this.gameId}/export`, {
      method: "POST",
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          alert("Résultats exportés: " + data.filepath);
        } else {
          alert("Erreur: " + data.error);
        }
      });
  }

  newGame() {
    window.location.href = "/";
  }

  showWaiting(message = "Veuillez patienter...") {
    const modal = document.getElementById("waiting-modal");
    document.getElementById("waiting-message").textContent = message;
    modal.classList.remove("hidden");
    modal.classList.add("show");
  }

  hideWaiting() {
    document.getElementById("waiting-modal").classList.add("hidden");
  }

  init(gameId, playerPseudo) {
    this.gameId = gameId;
    this.playerPseudo = playerPseudo;
  }
}

// Initialize when DOM is ready
document.addEventListener("DOMContentLoaded", () => {
  const gameId = document
    .querySelector(".game-id")
    ?.textContent.replace("ID: ", "");
  const playerPseudo = document
    .querySelector(".player-name")
    ?.textContent.replace("👤 ", "");

  window.game = new PlanningPokerGame();
  window.game.init(gameId, playerPseudo);
});
