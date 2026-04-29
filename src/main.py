#!/usr/bin/env python3
"""
图灵知识图谱 - 主程序
从 Wikidata API 提取数据并构建完整的可视化知识图谱
"""

import json
import time
import shutil
from pathlib import Path
from datetime import datetime

from wikidata_extractor import WikidataExtractor
from data_processor import DataProcessor

def generate_visualization_data(kg_data: dict) -> dict:
    """生成可视化所需的数据格式"""
    
    # 创建节点数据
    nodes = []
    node_id_map = {}
    
    for entity in kg_data['entities']:
        node_id = entity['id']
        node_id_map[node_id] = len(nodes)
        
        # 根据类型设置颜色
        type_colors = {
            'Person': '#FF6B6B',
            'Concept': '#4ECDC4',
            'Institution': '#45B7D1',
            'Publication': '#96CEB4',
            'Award': '#F7B731',
            'Event': '#FFA500',
            'Location': '#A8E6CF',
            'Technology': '#FFD93D'
        }
        
        node = {
            'id': node_id,
            'name': entity['name'],
            'type': entity['type'],
            'color': type_colors.get(entity['type'], '#CCCCCC'),
            'attributes': entity.get('attributes', {}),
            'group': entity['type']
        }
        nodes.append(node)
    
    # 创建链接数据
    links = []
    
    for rel in kg_data['relationships']:
        source_id = rel['subject']
        target_id = rel['object']
        
        if source_id in node_id_map and target_id in node_id_map:
            link = {
                'source': node_id_map[source_id],
                'target': node_id_map[target_id],
                'type': rel['predicate'],
                'value': 1
            }
            links.append(link)
    
    return {
        'nodes': nodes,
        'links': links,
        'metadata': kg_data['metadata']
    }

def update_visualization_files(visualization_data: dict):
    """更新可视化文件"""
    
    # 可视化目录
    vis_dir = Path(__file__).parent.parent / "visualization"
    data_file = vis_dir / "data" / "kg_data.json"
    
    # 确保数据目录存在
    data_file.parent.mkdir(parents=True, exist_ok=True)
    
    # 保存可视化数据
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(visualization_data, f, ensure_ascii=False, indent=2)
    
    # 更新 index.html 中的数据文件引用
    index_file = vis_dir / "index.html"
    
    if index_file.exists():
        with open(index_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 确保数据文件路径正确
        if 'data/kg_data.json' not in content:
            # 在适当位置插入数据加载代码
            script_insert = '''
        <!-- 动态加载知识图谱数据 -->
        <script>
            fetch('data/kg_data.json')
                .then(response => response.json())
                .then(data => initializeGraph(data))
                .catch(error => console.error('数据加载失败:', error));
        </script>
        '''
            
            # 在 body 结束前插入
            if '</body>' in content:
                content = content.replace('</body>', script_insert + '\n</body>')
        
        with open(index_file, 'w', encoding='utf-8') as f:
            f.write(content)
    
    print(f"✓ 可视化数据已更新: {data_file}")

def main():
    """主函数 - 生成完整的可视化知识图谱"""
    print("=== 图灵知识图谱 - 完整构建流程 ===")
    print("开始时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print()
    
    # 步骤1: 数据提取
    print("步骤1: 从 Wikidata API 提取数据")
    print("-" * 50)
    
    extractor = WikidataExtractor()
    
    # 提取所有数据
    print("正在提取图灵相关数据...")
    raw_data = extractor.extract_all_data()
    
    # 保存原始数据到 data 目录
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    raw_data_file = data_dir / "turing_raw_data.json"
    
    with open(raw_data_file, 'w', encoding='utf-8') as f:
        json.dump(raw_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 数据提取完成 (已保存到: {raw_data_file})")
    print()
    
    # 步骤2: 数据结构化
    print("步骤2: 数据转换与结构化")
    print("-" * 50)
    
    processor = DataProcessor()
    kg_data = processor.process_all_data(raw_data)
    
    # 保存处理后的数据到 data 目录
    data_dir = Path(__file__).parent.parent / "data"
    processed_data_file = data_dir / "turing_kg.json"
    
    with open(processed_data_file, 'w', encoding='utf-8') as f:
        json.dump(kg_data, f, ensure_ascii=False, indent=2)
    
    print(f"✓ 数据结构化完成 (已保存到: {processed_data_file})")
    print()
    
    # 步骤3: 生成可视化数据
    print("步骤3: 生成可视化数据")
    print("-" * 50)
    
    visualization_data = generate_visualization_data(kg_data)
    update_visualization_files(visualization_data)
    
    print("✓ 可视化数据生成完成")
    print()
    
    # 步骤4: 生成统计报告
    print("步骤4: 生成统计报告")
    print("-" * 50)
    
    # 实体类型统计
    entity_types = {}
    for entity in kg_data['entities']:
        entity_type = entity.get('type', 'Unknown')
        entity_types[entity_type] = entity_types.get(entity_type, 0) + 1
    
    # 关系类型统计
    relation_types = {}
    for rel in kg_data['relationships']:
        predicate = rel.get('predicate', 'Unknown')
        relation_types[predicate] = relation_types.get(predicate, 0) + 1
    
    # 最终统计信息
    print("=== 知识图谱构建完成 ===")
    print("完成时间:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print()
    print("📊 知识图谱统计:")
    print(f"  实体总数: {kg_data['metadata']['total_entities']}")
    print(f"  关系总数: {kg_data['metadata']['total_relationships']}")
    print()
    print("🏷️ 实体类型分布:")
    for entity_type, count in sorted(entity_types.items(), key=lambda x: x[1], reverse=True):
        print(f"  {entity_type}: {count}")
    print()
    print("🔗 关系类型分布:")
    for rel_type, count in sorted(relation_types.items(), key=lambda x: x[1], reverse=True):
        print(f"  {rel_type}: {count}")
    print()
    print("🌐 可视化访问:")
    print(f"  打开文件: visualization/index.html")
    print(f"  或直接访问: file://{Path(__file__).parent.parent / 'visualization' / 'index.html'}")
    print()
    print("💡 提示:")
    print("  - 可视化页面支持节点拖拽、缩放、点击查看详情")
    print("  - 不同颜色的节点代表不同的实体类型")
    print("  - 鼠标悬停可查看关系类型")

if __name__ == "__main__":
    main()
