const fs = require('fs');
const path = require('path');

const icons = [
    { name: 'icon-144x144.png', size: '144x144' },
    { name: 'icon-192x192.png', size: '192x192' },
    { name: 'icon-512x512.png', size: '512x512' }
];

const publicDir = path.join(__dirname, '../public/icons');

if (!fs.existsSync(publicDir)) {
    fs.mkdirSync(publicDir, { recursive: true });
}

async function downloadIcons() {
    console.log(`⬇️  Downloading placeholder icons to ${publicDir}...`);

    for (const icon of icons) {
        const filePath = path.join(publicDir, icon.name);
        const url = `https://placehold.co/${icon.size}/22c55e/ffffff.png?text=${icon.size}`;

        try {
            const res = await fetch(url);
            if (!res.ok) throw new Error(`Status ${res.status}`);
            const buffer = await res.arrayBuffer();
            fs.writeFileSync(filePath, Buffer.from(buffer));
            console.log(`✅ Generated ${icon.name}`);
        } catch (err) {
            console.error(`❌ Error downloading ${icon.name}: ${err.message}`);
        }
    }
}

downloadIcons();