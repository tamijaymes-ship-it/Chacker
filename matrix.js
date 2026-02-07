class MatrixRain {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.drops = [];
        this.characters = "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789$+-*/=%\"'#&_(),.;:?!\\|{}<>[]^~";
        this.fontSize = 14;
        this.columns = 0;
        this.initialize();
        this.animate();
        
        window.addEventListener('resize', () => this.resize());
    }
    
    initialize() {
        this.resize();
        this.createDrops();
    }
    
    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        this.columns = Math.floor(this.canvas.width / this.fontSize);
        this.drops = [];
        this.createDrops();
    }
    
    createDrops() {
        for (let i = 0; i < this.columns; i++) {
            this.drops[i] = Math.floor(Math.random() * this.canvas.height / this.fontSize);
        }
    }
    
    draw() {
        // Semi-transparent black background for trail effect
        this.ctx.fillStyle = 'rgba(0, 0, 0, 0.04)';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Draw characters
        this.ctx.font = `${this.fontSize}px 'Roboto Mono', monospace`;
        
        for (let i = 0; i < this.drops.length; i++) {
            // Random character
            const char = this.characters[Math.floor(Math.random() * this.characters.length)];
            
            // Position
            const x = i * this.fontSize;
            const y = this.drops[i] * this.fontSize;
            
            // Gradient color based on position
            const gradient = this.ctx.createLinearGradient(0, y, 0, y + this.fontSize);
            
            if (i % 3 === 0) {
                // Blue gradient
                gradient.addColorStop(0, '#00ffff');
                gradient.addColorStop(0.5, '#0080ff');
                gradient.addColorStop(1, '#0040ff');
            } else if (i % 3 === 1) {
                // Pink gradient
                gradient.addColorStop(0, '#ff00ff');
                gradient.addColorStop(0.5, '#ff0080');
                gradient.addColorStop(1, '#ff0040');
            } else {
                // Green gradient
                gradient.addColorStop(0, '#00ff80');
                gradient.addColorStop(0.5, '#00cc66');
                gradient.addColorStop(1, '#00994d');
            }
            
            this.ctx.fillStyle = gradient;
            this.ctx.fillText(char, x, y);
            
            // Reset drop when it reaches bottom
            if (y > this.canvas.height && Math.random() > 0.975) {
                this.drops[i] = 0;
            }
            
            // Move drop down
            this.drops[i]++;
        }
    }
    
    animate() {
        this.draw();
        requestAnimationFrame(() => this.animate());
    }
}

// Initialize Matrix Rain when page loads
document.addEventListener('DOMContentLoaded', () => {
    new MatrixRain('matrixCanvas');
    
    // Create floating particles
    createParticles();
});

function createParticles() {
    const container = document.querySelector('.particles-container');
    const colors = ['#ff0080', '#00ffff', '#ff00ff', '#00ff80', '#0080ff'];
    
    for (let i = 0; i < 50; i++) {
        const particle = document.createElement('div');
        particle.className = 'particle';
        
        // Random properties
        const size = Math.random() * 3 + 1;
        const color = colors[Math.floor(Math.random() * colors.length)];
        const left = Math.random() * 100;
        const duration = Math.random() * 20 + 10;
        const delay = Math.random() * 5;
        
        // Apply styles
        particle.style.width = `${size}px`;
        particle.style.height = `${size}px`;
        particle.style.background = color;
        particle.style.left = `${left}vw`;
        particle.style.animationDuration = `${duration}s`;
        particle.style.animationDelay = `${delay}s`;
        
        container.appendChild(particle);
    }
}