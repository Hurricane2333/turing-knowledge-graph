#!/usr/bin/env python3
"""
数据处理器 - 将 Wikidata 原始数据转换为知识图谱格式
"""

import json
import re
from typing import Dict, List, Any
from pathlib import Path
from datetime import datetime

class DataProcessor:
    """数据处理器"""
    
    def __init__(self):
        self.entity_counter = 0
        self.relationship_counter = 0
        self.entity_id_map = {}  # 映射 Wikidata ID 到本地实体 ID
    
    def generate_entity_id(self, wikidata_id: str, entity_type: str) -> str:
        """生成本地实体 ID"""
        if wikidata_id in self.entity_id_map:
            return self.entity_id_map[wikidata_id]
        
        # 从 Wikidata ID 提取数字部分
        qid_match = re.search(r'Q(\d+)', wikidata_id)
        if qid_match:
            base_id = qid_match.group(1)
        else:
            base_id = str(self.entity_counter)
            self.entity_counter += 1
        
        # 根据类型生成 ID
        type_prefix = {
            'Person': 'Person',
            'Concept': 'Concept', 
            'Institution': 'Institution',
            'Publication': 'Publication',
            'Award': 'Award',
            'Event': 'Event',
            'Location': 'Location',
            'Technology': 'Technology'
        }.get(entity_type, 'Entity')
        
        entity_id = f"{type_prefix}_{base_id}"
        self.entity_id_map[wikidata_id] = entity_id
        return entity_id
    
    def extract_name_from_wikidata_url(self, url: str) -> str:
        """从 Wikidata URL 提取名称"""
        # 如果是 Wikidata 实体 URL，提取实体名称
        if 'wikidata.org' in url and '/entity/' in url:
            return url.split('/')[-1]
        return url
    
    def get_entity_label(self, wikidata_url: str, raw_data: Dict[str, Any]) -> str:
        """从原始数据中获取实体的标签"""
        # 从 URL 中提取 QID
        qid = wikidata_url.split('/')[-1] if '/' in wikidata_url else wikidata_url
        
        # 检查各个数据部分中的标签
        for section in ['education', 'workplaces', 'publications', 'awards', 'influences']:
            for item in raw_data.get(section, []):
                # 检查 URL 或 QID 匹配
                item_url = item.get('institution', item.get('workplace', item.get('publication', item.get('award', item.get('influenced', '')))))
                if item_url and (item_url == wikidata_url or item_url.endswith(qid)):
                    # 根据section类型获取正确的标签字段
                    label_key = {
                        'education': 'institutionLabel',
                        'workplaces': 'workplaceLabel', 
                        'publications': 'publicationLabel',
                        'awards': 'awardLabel',
                        'influences': 'influencedLabel'
                    }.get(section, '')
                    
                    if label_key and label_key in item:
                        label = item[label_key]
                        # 如果标签不是QID格式，返回标签
                        if not label.startswith('Q') or not label[1:].isdigit():
                            return label
        
        # 如果所有方法都失败，返回QID
        return qid
    
    def process_basic_info(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理图灵的基本信息"""
        basic_info = raw_data.get('basic_info', {})
        
        entity = {
            'id': 'Turing_Alan',
            'name': '艾伦·图灵',
            'type': 'Person',
            'attributes': {
                'full_name': 'Alan Mathison Turing',
                'birth_date': basic_info.get('birthDate', '1912-06-23'),
                'death_date': basic_info.get('deathDate', '1954-06-07'),
                'nationality': '英国',
                'field': ['数学', '计算机科学', '密码分析', '理论生物学', '逻辑学'],
                'title': ['计算机科学之父', '人工智能之父']
            }
        }
        
        # 添加 Wikidata 原始信息
        if 'itemLabel' in basic_info:
            entity['attributes']['wikidata_label'] = basic_info['itemLabel']
        
        return entity
    
    def process_education(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """处理教育经历"""
        education_data = raw_data.get('education', [])
        entities = []
        
        for edu in education_data:
            institution_url = edu.get('institution', '')
            if not institution_url:
                continue
                
            entity_id = self.generate_entity_id(institution_url, 'Institution')
            entity_name = self.get_entity_label(institution_url, raw_data)
            
            # 如果名称仍然是 URL，使用默认名称
            if 'wikidata.org' in entity_name:
                entity_name = f"教育机构_{entity_id.split('_')[-1]}"
            
            institution_entity = {
                'id': entity_id,
                'name': entity_name,
                'type': 'Institution',
                'attributes': {
                    'role': '教育机构',
                    'period_start': edu.get('startDate', ''),
                    'period_end': edu.get('endDate', ''),
                    'degree': edu.get('degree', '')
                }
            }
            entities.append(institution_entity)
        
        return entities
    
    def process_workplaces(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """处理工作机构"""
        workplace_data = raw_data.get('workplaces', [])
        entities = []
        
        for workplace in workplace_data:
            workplace_url = workplace.get('workplace', '')
            if not workplace_url:
                continue
                
            entity_id = self.generate_entity_id(workplace_url, 'Institution')
            entity_name = self.get_entity_label(workplace_url, raw_data)
            
            # 如果名称仍然是 URL，使用默认名称
            if 'wikidata.org' in entity_name:
                entity_name = f"工作机构_{entity_id.split('_')[-1]}"
            
            workplace_entity = {
                'id': entity_id,
                'name': entity_name,
                'type': 'Institution',
                'attributes': {
                    'role': '工作机构',
                    'period_start': workplace.get('startDate', ''),
                    'period_end': workplace.get('endDate', ''),
                    'position': workplace.get('position', '')
                }
            }
            entities.append(workplace_entity)
        
        return entities
    
    def process_publications(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """处理出版物"""
        publication_data = raw_data.get('publications', [])
        entities = []
        
        for pub in publication_data:
            pub_url = pub.get('publication', '')
            if not pub_url:
                continue
                
            entity_id = self.generate_entity_id(pub_url, 'Publication')
            entity_name = self.get_entity_label(pub_url, raw_data)
            
            # 如果名称仍然是 URL，使用默认名称
            if 'wikidata.org' in entity_name:
                entity_name = f"出版物_{entity_id.split('_')[-1]}"
            
            pub_entity = {
                'id': entity_id,
                'name': entity_name,
                'type': 'Publication',
                'attributes': {
                    'year': pub.get('publicationDate', ''),
                    'language': pub.get('language', '')
                }
            }
            entities.append(pub_entity)
        
        return entities
    
    def process_awards(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """处理奖项"""
        award_data = raw_data.get('awards', [])
        entities = []
        
        for award in award_data:
            award_url = award.get('award', '')
            if not award_url:
                continue
                
            entity_id = self.generate_entity_id(award_url, 'Award')
            entity_name = self.get_entity_label(award_url, raw_data)
            
            # 如果名称仍然是 URL，使用默认名称
            if 'wikidata.org' in entity_name:
                entity_name = f"奖项_{entity_id.split('_')[-1]}"
            
            award_entity = {
                'id': entity_id,
                'name': entity_name,
                'type': 'Award',
                'attributes': {
                    'year_awarded': award.get('awardDate', ''),
                    'awarding_body': ''
                }
            }
            entities.append(award_entity)
        
        return entities
    
    def process_influences(self, raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """处理影响关系"""
        influence_data = raw_data.get('influences', [])
        entities = []
        
        for influence in influence_data:
            person_url = influence.get('influenced', '')
            if not person_url:
                continue
                
            entity_id = self.generate_entity_id(person_url, 'Person')
            entity_name = self.get_entity_label(person_url, raw_data)
            
            # 如果名称仍然是 URL，使用默认名称
            if 'wikidata.org' in entity_name:
                entity_name = f"人物_{entity_id.split('_')[-1]}"
            
            person_entity = {
                'id': entity_id,
                'name': entity_name,
                'type': 'Person',
                'attributes': {
                    'relation_type': influence.get('relation', '')
                }
            }
            entities.append(person_entity)
        
        return entities
    
    def build_relationships(self, entities: List[Dict[str, Any]], raw_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """构建关系网络"""
        relationships = []
        
        # 教育关系
        for edu in raw_data.get('education', []):
            institution_url = edu.get('institution', '')
            if institution_url:
                institution_id = self.generate_entity_id(institution_url, 'Institution')
                relationships.append({
                    'subject': 'Turing_Alan',
                    'predicate': 'studied_at',
                    'object': institution_id
                })
        
        # 工作关系
        for workplace in raw_data.get('workplaces', []):
            workplace_url = workplace.get('workplace', '')
            if workplace_url:
                workplace_id = self.generate_entity_id(workplace_url, 'Institution')
                relationships.append({
                    'subject': 'Turing_Alan',
                    'predicate': 'worked_at',
                    'object': workplace_id
                })
        
        # 出版物关系
        for pub in raw_data.get('publications', []):
            pub_url = pub.get('publication', '')
            if pub_url:
                pub_id = self.generate_entity_id(pub_url, 'Publication')
                relationships.append({
                    'subject': 'Turing_Alan',
                    'predicate': 'authored',
                    'object': pub_id
                })
        
        # 奖项关系
        for award in raw_data.get('awards', []):
            award_url = award.get('award', '')
            if award_url:
                award_id = self.generate_entity_id(award_url, 'Award')
                relationships.append({
                    'subject': 'Turing_Alan',
                    'predicate': 'awarded',
                    'object': award_id
                })
        
        # 影响关系
        for influence in raw_data.get('influences', []):
            person_url = influence.get('influenced', '')
            if person_url:
                person_id = self.generate_entity_id(person_url, 'Person')
                relation_type = influence.get('relation', '')
                
                if relation_type == 'influenced_by':
                    relationships.append({
                        'subject': 'Turing_Alan',
                        'predicate': 'influenced_by',
                        'object': person_id
                    })
                elif relation_type == 'influenced':
                    relationships.append({
                        'subject': person_id,
                        'predicate': 'influenced_by',
                        'object': 'Turing_Alan'
                    })
        
        return relationships
    
    def process_all_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """处理所有数据"""
        print("开始处理 Wikidata 原始数据...")
        
        # 处理各个数据部分
        turing_entity = self.process_basic_info(raw_data)
        education_entities = self.process_education(raw_data)
        workplace_entities = self.process_workplaces(raw_data)
        publication_entities = self.process_publications(raw_data)
        award_entities = self.process_awards(raw_data)
        influence_entities = self.process_influences(raw_data)
        
        # 合并所有实体
        all_entities = [turing_entity] + education_entities + workplace_entities + \
                      publication_entities + award_entities + influence_entities
        
        # 构建关系
        relationships = self.build_relationships(all_entities, raw_data)
        
        # 创建知识图谱数据结构
        kg_data = {
            'metadata': {
                'total_entities': len(all_entities),
                'total_relationships': len(relationships),
                'source': 'Wikidata API',
                'extraction_date': datetime.now().isoformat(),
                'version': '1.0'
            },
            'entities': all_entities,
            'relationships': relationships
        }
        
        print("数据处理完成!")
        return kg_data

def main():
    """主函数 - 测试数据处理"""
    # 加载原始数据
    raw_data_path = Path(__file__).parent.parent / "data" / "wikidata_raw" / "turing_raw_data.json"
    
    if not raw_data_path.exists():
        print("请先运行 wikidata_extractor.py 提取原始数据")
        return
    
    with open(raw_data_path, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)
    
    # 处理数据
    processor = DataProcessor()
    kg_data = processor.process_all_data(raw_data)
    
    # 保存处理后的数据
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    with open(data_dir / "turing_kg.json", 'w', encoding='utf-8') as f:
        json.dump(kg_data, f, ensure_ascii=False, indent=2)
    
    print(f"处理后的知识图谱数据已保存到: {data_dir / 'turing_kg.json'}")
    
    # 打印统计信息
    print("\n=== 数据处理统计 ===")
    print(f"实体总数: {kg_data['metadata']['total_entities']}")
    print(f"关系总数: {kg_data['metadata']['total_relationships']}")

if __name__ == "__main__":
    main()
