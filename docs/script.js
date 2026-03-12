// PtoolKit Documentation JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // スムーズスクロール機能
    const navLinks = document.querySelectorAll('.sidebar a[href^="#"]');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            const targetSection = document.querySelector(targetId);
            
            if (targetSection) {
                const offsetTop = targetSection.offsetTop - 100;
                
                window.scrollTo({
                    top: offsetTop,
                    behavior: 'smooth'
                });
                
                // アクティブリンクのハイライト
                updateActiveLink(this);
            }
        });
    });
    
    // スクロール時のアクティブリンク更新
    window.addEventListener('scroll', function() {
        const sections = document.querySelectorAll('.content-section');
        const navLinks = document.querySelectorAll('.sidebar a[href^="#"]');
        
        let current = '';
        
        sections.forEach(section => {
            const sectionTop = section.offsetTop - 150;
            const sectionHeight = section.clientHeight;
            
            if (window.pageYOffset >= sectionTop && window.pageYOffset < sectionTop + sectionHeight) {
                current = section.getAttribute('id');
            }
        });
        
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('href') === '#' + current) {
                link.classList.add('active');
            }
        });
    });
    
    // アクティブリンクの更新関数
    function updateActiveLink(activeLink) {
        document.querySelectorAll('.sidebar a').forEach(link => {
            link.classList.remove('active');
        });
        activeLink.classList.add('active');
    }
    
    // コードブロックのコピー機能
    const codeBlocks = document.querySelectorAll('.code-block');
    
    codeBlocks.forEach(block => {
        const copyButton = document.createElement('button');
        copyButton.className = 'copy-button';
        copyButton.innerHTML = '<i class="fas fa-copy"></i> コピー';
        copyButton.style.cssText = `
            position: absolute;
            top: 10px;
            right: 10px;
            background: #3498db;
            color: white;
            border: none;
            padding: 8px 12px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 12px;
            transition: background 0.3s ease;
        `;
        
        block.style.position = 'relative';
        block.appendChild(copyButton);
        
        copyButton.addEventListener('click', function() {
            const code = block.querySelector('code').textContent;
            navigator.clipboard.writeText(code).then(() => {
                const originalText = copyButton.innerHTML;
                copyButton.innerHTML = '<i class="fas fa-check"></i> コピー完了';
                copyButton.style.background = '#27ae60';
                
                setTimeout(() => {
                    copyButton.innerHTML = originalText;
                    copyButton.style.background = '#3498db';
                }, 2000);
            });
        });
    });
    
    // レスポンシブメニューの切り替え
    const menuToggle = document.createElement('button');
    menuToggle.className = 'menu-toggle';
    menuToggle.innerHTML = '<i class="fas fa-bars"></i>';
    menuToggle.style.cssText = `
        display: none;
        position: fixed;
        top: 20px;
        left: 20px;
        z-index: 1000;
        background: #3498db;
        color: white;
        border: none;
        padding: 10px;
        border-radius: 5px;
        cursor: pointer;
        font-size: 18px;
    `;
    
    document.body.appendChild(menuToggle);
    
    // レスポンシブ対応
    function handleResize() {
        if (window.innerWidth <= 768) {
            menuToggle.style.display = 'block';
            document.querySelector('.sidebar').style.transform = 'translateX(-100%)';
            document.querySelector('.sidebar').style.transition = 'transform 0.3s ease';
        } else {
            menuToggle.style.display = 'none';
            document.querySelector('.sidebar').style.transform = 'translateX(0)';
        }
    }
    
    window.addEventListener('resize', handleResize);
    handleResize();
    
    // メニュートグル
    menuToggle.addEventListener('click', function() {
        const sidebar = document.querySelector('.sidebar');
        const isOpen = sidebar.style.transform === 'translateX(0px)' || sidebar.style.transform === '';
        
        if (isOpen) {
            sidebar.style.transform = 'translateX(-100%)';
        } else {
            sidebar.style.transform = 'translateX(0)';
        }
    });
    
    
    // ツールチップ機能
    const methodDocs = document.querySelectorAll('.method-doc');
    
    methodDocs.forEach(doc => {
        const methodName = doc.querySelector('h4').textContent;
        const tooltip = document.createElement('div');
        tooltip.className = 'tooltip';
        tooltip.textContent = methodName;
        tooltip.style.cssText = `
            position: absolute;
            background: #2c3e50;
            color: white;
            padding: 8px 12px;
            border-radius: 5px;
            font-size: 12px;
            opacity: 0;
            pointer-events: none;
            transition: opacity 0.3s ease;
            z-index: 1000;
            max-width: 200px;
            word-wrap: break-word;
        `;
        
        doc.style.position = 'relative';
        doc.appendChild(tooltip);
        
        doc.addEventListener('mouseenter', function() {
            tooltip.style.opacity = '1';
        });

        doc.addEventListener('mousemove', function(e) {
            // e.offsetX/Y を使用して要素内での相対位置を取得
            tooltip.style.left = e.offsetX + 15 + 'px';
            tooltip.style.top = e.offsetY + 15 + 'px';
        });
        
        doc.addEventListener('mouseleave', function() {
            tooltip.style.opacity = '0';
        });
    });
    
    // ダークモード切り替え
    const darkModeToggle = document.createElement('button');
    darkModeToggle.className = 'dark-mode-toggle';
    darkModeToggle.innerHTML = '<i class="fas fa-moon"></i>';
    darkModeToggle.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 1000;
        background: #2c3e50;
        color: white;
        border: none;
        padding: 10px;
        border-radius: 50%;
        cursor: pointer;
        font-size: 16px;
        width: 40px;
        height: 40px;
        transition: background 0.3s ease;
    `;
    
    document.body.appendChild(darkModeToggle);
    
    let isDarkMode = false;
    
    darkModeToggle.addEventListener('click', function() {
        isDarkMode = !isDarkMode;
        
        if (isDarkMode) {
            document.body.classList.add('dark-mode');
            this.innerHTML = '<i class="fas fa-sun"></i>';
            this.style.background = '#f39c12';
        } else {
            document.body.classList.remove('dark-mode');
            this.innerHTML = '<i class="fas fa-moon"></i>';
            this.style.background = '#2c3e50';
        }
    });
    
    // ダークモード用CSS
    const darkModeCSS = `
        .dark-mode {
            background-color: #1a1a1a !important;
            color: #ecf0f1 !important;
        }
        
        .dark-mode .card {
            background: #2c2c2c !important;
            color: #ecf0f1 !important;
        }
        
        .dark-mode .method-doc {
            background: #34495e !important;
            border-color: #2c3e50 !important;
        }
        
        .dark-mode .method-doc h4 {
            background: #2c3e50 !important;
            color: #ecf0f1 !important;
        }
    `;
    
    const style = document.createElement('style');
    style.textContent = darkModeCSS;
    document.head.appendChild(style);
    
    // 初期化完了メッセージ
    console.log('PtoolKit Documentation loaded successfully!');
}); 