// 知识图谱数据加载器 - 从 data/ 目录读取实体和关系
let graphData = { nodes: [], links: [] };

// 颜色映射 - 支持8种实体类型
const colorMap = {
    Person: "#FF6B6B",
    Concept: "#4ECDC4",
    Institution: "#45B7D1",
    Publication: "#96CEB4",
    Award: "#F7B731",
    Event: "#FFA500",  // 新增Event类型
    Location: "#A0A0A0",
    Technology: "#B580D1"
};

const sizeMap = {
    Person: 28,
    Concept: 22,
    Institution: 24,
    Publication: 18,
    Award: 20,
    Event: 22,        // 新增Event类型
    Location: 16,
    Technology: 20
};

// 加载数据
async function loadGraphData() {
    try {
        const entitiesResp = await fetch('../data/entities.json');
        const entitiesJson = await entitiesResp.json();
        const entities = entitiesJson.entities;

        const relsResp = await fetch('../data/relationships.json');
        const relsJson = await relsResp.json();
        const relationships = relsJson.relationships;

        // 构建节点数组
        const nodes = entities.map(e => ({
            id: e.id,
            name: e.name,
            type: e.type,
            fullName: e.attributes?.full_name || e.name,
            birth: e.attributes?.birth_date,
            death: e.attributes?.death_date,
            field: e.attributes?.field ? (Array.isArray(e.attributes.field) ? e.attributes.field.join(', ') : e.attributes.field) : null,
            definition: e.attributes?.definition,
            year: e.attributes?.year_proposed || e.attributes?.year
        }));

        // 构建链接数组
        const links = relationships.map(rel => ({
            source: rel.subject,
            target: rel.object,
            relation: rel.predicate
        }));

        graphData = { nodes, links };

        // 更新统计信息
        document.getElementById("nodeCount").innerText = nodes.length;
        document.getElementById("edgeCount").innerText = links.length;
        const uniqueRelations = new Set(links.map(l => l.relation));
        document.getElementById("relationTypeCount").innerText = uniqueRelations.size;

        // 初始化可视化
        initGraph();
    } catch (err) {
        console.error("加载数据失败:", err);
        document.getElementById("graph-container").innerHTML = `<div style="color:red; padding:20px;">错误：无法加载 data/ 目录下的 JSON 文件。请确保通过本地服务器访问（如 VS Code Live Server 或 GitHub Pages）。</div>`;
    }
}

// 初始化 D3 图（代码与之前类似，但使用 graphData）
let svg, g, simulation, tooltip;
let width, height;

function initGraph() {
    const container = document.getElementById("graph-container");
    width = container.clientWidth;
    height = container.clientHeight;

    // 创建 SVG
    svg = d3.select("#graph-container")
        .append("svg")
        .attr("width", width)
        .attr("height", height)
        .call(d3.zoom().on("zoom", (event) => {
            g.attr("transform", event.transform);
        }));

    g = svg.append("g");

    // 工具提示
    tooltip = d3.select("body").append("div")
        .attr("class", "tooltip")
        .style("opacity", 0);

    // 力导向仿真
    simulation = d3.forceSimulation(graphData.nodes)
        .force("link", d3.forceLink(graphData.links).id(d => d.id).distance(120))
        .force("charge", d3.forceManyBody().strength(-300))
        .force("center", d3.forceCenter(width/2, height/2))
        .force("collision", d3.forceCollide().radius(35));

    // 绘制连线
    const link = g.append("g")
        .selectAll("line")
        .data(graphData.links)
        .enter()
        .append("line")
        .attr("stroke", "#999")
        .attr("stroke-opacity", 0.6)
        .attr("stroke-width", 1.5);

    // 绘制节点组
    const node = g.append("g")
        .selectAll(".node")
        .data(graphData.nodes)
        .enter()
        .append("g")
        .attr("class", "node")
        .call(d3.drag()
            .on("start", dragStarted)
            .on("drag", dragged)
            .on("end", dragEnded));

    node.append("circle")
        .attr("r", d => sizeMap[d.type] || 20)
        .attr("fill", d => colorMap[d.type] || "#ccc")
        .attr("stroke", "#fff")
        .attr("stroke-width", 2)
        .on("mouseover", showTooltip)
        .on("mouseout", hideTooltip);

    node.append("text")
        .attr("class", "node-label")
        .attr("dy", d => sizeMap[d.type]/1.5 + 12)
        .text(d => d.name.length > 25 ? d.name.slice(0,22)+"..." : d.name)
        .style("font-size", "10px")
        .style("fill", "#333")
        .style("text-anchor", "middle");

    simulation.on("tick", () => {
        link.attr("x1", d => d.source.x)
            .attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x)
            .attr("y2", d => d.target.y);
        node.attr("transform", d => `translate(${d.x},${d.y})`);
    });

    function showTooltip(event, d) {
        let content = `<strong>${d.name}</strong><br/>类型: ${d.type}<br/>`;
        if (d.fullName && d.fullName !== d.name) content += `全名: ${d.fullName}<br/>`;
        if (d.birth) content += `出生: ${d.birth}<br/>`;
        if (d.death) content += `逝世: ${d.death}<br/>`;
        if (d.field) content += `领域: ${d.field}<br/>`;
        if (d.year) content += `年份: ${d.year}<br/>`;
        if (d.definition) content += `定义: ${d.definition.substring(0,100)}${d.definition.length>100?'...':''}<br/>`;
        tooltip.html(content)
            .style("opacity", 0.9)
            .style("left", (event.pageX+10)+"px")
            .style("top", (event.pageY-28)+"px");
    }
    function hideTooltip() { tooltip.style("opacity", 0); }
    function dragStarted(event,d) { if(!event.active) simulation.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y; }
    function dragged(event,d) { d.fx = event.x; d.fy = event.y; }
    function dragEnded(event,d) { if(!event.active) simulation.alphaTarget(0); d.fx = null; d.fy = null; }
}

// 导出 PNG
function exportPNG() {
    html2canvas(document.getElementById("graph-container"), { scale: 2 }).then(canvas => {
        const link = document.createElement('a');
        link.download = 'turing-kg.png';
        link.href = canvas.toDataURL();
        link.click();
    }).catch(() => alert("截图失败，请检查控制台"));
}

// 更新实体类型分布统计
function updateEntityTypeStats(nodes) {
    const typeCounts = {};
    nodes.forEach(node => {
        typeCounts[node.type] = (typeCounts[node.type] || 0) + 1;
    });
    
    const statsContainer = document.getElementById("entityTypeStats");
    if (statsContainer) {
        statsContainer.innerHTML = Object.entries(typeCounts)
            .sort((a, b) => b[1] - a[1])
            .map(([type, count]) => 
                `<div class="stat-item">
                    <span class="stat-label">${type}</span>
                    <span class="stat-value">${count}</span>
                </div>`
            ).join('');
    }
}

// 绑定按钮事件
document.addEventListener("DOMContentLoaded", () => {
    loadGraphData();
    document.getElementById("exportPNG").addEventListener("click", exportPNG);
});
