#!/usr/bin/env python3
"""
Wikidata 数据提取模块
从 Wikidata API 提取艾伦·图灵相关的结构化数据
"""

import requests
import json
import time
from typing import Dict, List, Any
from pathlib import Path

class WikidataExtractor:
    """Wikidata 数据提取器"""
    
    def __init__(self):
        self.sparql_endpoint = "https://query.wikidata.org/sparql"
        self.turing_qid = "Q7251"  # 艾伦·图灵的 Wikidata ID
        self.headers = {
            'User-Agent': 'Turing-Knowledge-Graph/1.0',
            'Accept': 'application/sparql-results+json'
        }
    
    def execute_sparql_query(self, query: str) -> Dict[str, Any]:
        """执行 SPARQL 查询"""
        try:
            response = requests.get(
                self.sparql_endpoint,
                params={'query': query, 'format': 'json'},
                headers=self.headers
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"查询失败: {e}")
            return {}
    
    def extract_turing_basic_info(self) -> Dict[str, Any]:
        """提取图灵的基本信息"""
        query = """
        SELECT ?item ?itemLabel ?birthDate ?deathDate ?birthPlace ?deathPlace 
               ?nationality ?field ?occupation ?image
        WHERE {
          wd:Q7251 wdt:P31 wd:Q5;  # 是人类
                 rdfs:label ?itemLabel.
          OPTIONAL { wd:Q7251 wdt:P569 ?birthDate. }
          OPTIONAL { wd:Q7251 wdt:P570 ?deathDate. }
          OPTIONAL { wd:Q7251 wdt:P19 ?birthPlace. }
          OPTIONAL { wd:Q7251 wdt:P20 ?deathPlace. }
          OPTIONAL { wd:Q7251 wdt:P27 ?nationality. }
          OPTIONAL { wd:Q7251 wdt:P101 ?field. }
          OPTIONAL { wd:Q7251 wdt:P106 ?occupation. }
          OPTIONAL { wd:Q7251 wdt:P18 ?image. }
          FILTER(LANG(?itemLabel) = "zh")
        }
        """
        
        result = self.execute_sparql_query(query)
        return self._parse_basic_info(result)
    
    def extract_turing_education(self) -> List[Dict[str, Any]]:
        """提取图灵的教育经历"""
        query = """
        SELECT ?institution ?institutionLabel ?startDate ?endDate ?degree
        WHERE {
          wd:Q7251 p:P69 ?educationStatement.
          ?educationStatement ps:P69 ?institution.
          OPTIONAL { ?educationStatement pq:P580 ?startDate. }
          OPTIONAL { ?educationStatement pq:P582 ?endDate. }
          OPTIONAL { ?educationStatement pq:P512 ?degree. }
          SERVICE wikibase:label { 
            bd:serviceParam wikibase:language "zh,en".
          }
        }
        """
        
        result = self.execute_sparql_query(query)
        return self._parse_education(result)
    
    def extract_turing_workplaces(self) -> List[Dict[str, Any]]:
        """提取图灵的工作机构"""
        query = """
        SELECT ?workplace ?workplaceLabel ?startDate ?endDate ?position
        WHERE {
          wd:Q7251 p:P108 ?workStatement.
          ?workStatement ps:P108 ?workplace.
          OPTIONAL { ?workStatement pq:P580 ?startDate. }
          OPTIONAL { ?workStatement pq:P582 ?endDate. }
          OPTIONAL { ?workStatement pq:P39 ?position. }
          SERVICE wikibase:label { 
            bd:serviceParam wikibase:language "zh,en".
          }
        }
        """
        
        result = self.execute_sparql_query(query)
        return self._parse_workplaces(result)
    
    def extract_turing_publications(self) -> List[Dict[str, Any]]:
        """提取图灵的出版物"""
        query = """
        SELECT ?publication ?publicationLabel ?publicationDate ?language
        WHERE {
          wd:Q7251 wdt:P31 wd:Q5;
                 wdt:P50 ?publication.
          ?publication wdt:P31 wd:Q13442814.  # 学术文章
          OPTIONAL { ?publication wdt:P577 ?publicationDate. }
          OPTIONAL { ?publication wdt:P407 ?language. }
          SERVICE wikibase:label { 
            bd:serviceParam wikibase:language "zh,en".
          }
        }
        """
        
        result = self.execute_sparql_query(query)
        return self._parse_publications(result)
    
    def extract_turing_awards(self) -> List[Dict[str, Any]]:
        """提取图灵的奖项"""
        query = """
        SELECT ?award ?awardLabel ?awardDate
        WHERE {
          wd:Q7251 wdt:P166 ?award.
          OPTIONAL { wd:Q7251 p:P166 ?awardStatement.
                    ?awardStatement ps:P166 ?award.
                    ?awardStatement pq:P585 ?awardDate. }
          SERVICE wikibase:label { 
            bd:serviceParam wikibase:language "zh,en".
          }
        }
        """
        
        result = self.execute_sparql_query(query)
        return self._parse_awards(result)
    
    def extract_turing_influences(self) -> List[Dict[str, Any]]:
        """提取图灵的影响关系"""
        query = """
        SELECT ?influenced ?influencedLabel ?relation
        WHERE {
          {
            wd:Q7251 wdt:P737 ?influenced.  # 受...影响
            BIND("influenced_by" AS ?relation)
          } UNION {
            ?influenced wdt:P737 wd:Q7251.  # 影响了...
            BIND("influenced" AS ?relation)
          }
          SERVICE wikibase:label { 
            bd:serviceParam wikibase:language "zh,en".
          }
        }
        """
        
        result = self.execute_sparql_query(query)
        return self._parse_influences(result)
    
    def _parse_basic_info(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """解析基本信息"""
        if not result.get('results', {}).get('bindings'):
            return {}
        
        binding = result['results']['bindings'][0]
        info = {}
        
        for key, value in binding.items():
            if 'value' in value:
                info[key] = value['value']
        
        return info
    
    def _parse_education(self, result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """解析教育经历"""
        return self._parse_structured_data(result, ['institution', 'institutionLabel', 'startDate', 'endDate', 'degree'])
    
    def _parse_workplaces(self, result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """解析工作机构"""
        return self._parse_structured_data(result, ['workplace', 'workplaceLabel', 'startDate', 'endDate', 'position'])
    
    def _parse_publications(self, result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """解析出版物"""
        return self._parse_structured_data(result, ['publication', 'publicationLabel', 'publicationDate', 'language'])
    
    def _parse_awards(self, result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """解析奖项"""
        return self._parse_structured_data(result, ['award', 'awardLabel', 'awardDate'])
    
    def _parse_influences(self, result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """解析影响关系"""
        return self._parse_structured_data(result, ['influenced', 'influencedLabel', 'relation'])
    
    def _parse_structured_data(self, result: Dict[str, Any], fields: List[str]) -> List[Dict[str, Any]]:
        """通用结构化数据解析"""
        items = []
        
        if not result.get('results', {}).get('bindings'):
            return items
        
        for binding in result['results']['bindings']:
            item = {}
            for field in fields:
                if field in binding and 'value' in binding[field]:
                    item[field] = binding[field]['value']
            if item:
                items.append(item)
        
        return items
    
    def extract_all_data(self) -> Dict[str, Any]:
        """提取所有数据"""
        print("开始从 Wikidata 提取图灵相关数据...")
        
        data = {
            'basic_info': self.extract_turing_basic_info(),
            'education': self.extract_turing_education(),
            'workplaces': self.extract_turing_workplaces(),
            'publications': self.extract_turing_publications(),
            'awards': self.extract_turing_awards(),
            'influences': self.extract_turing_influences()
        }
        
        print("数据提取完成!")
        return data

def main():
    """主函数 - 测试数据提取"""
    extractor = WikidataExtractor()
    
    # 提取所有数据
    data = extractor.extract_all_data()
    
    # 保存原始数据
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    
    with open(data_dir / "turing_raw_data.json", 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"原始数据已保存到: {data_dir / 'turing_raw_data.json'}")
    
    # 打印统计信息
    print("\n=== 数据提取统计 ===")
    print(f"基本信息字段数: {len(data['basic_info'])}")
    print(f"教育经历: {len(data['education'])}")
    print(f"工作机构: {len(data['workplaces'])}")
    print(f"出版物: {len(data['publications'])}")
    print(f"奖项: {len(data['awards'])}")
    print(f"影响关系: {len(data['influences'])}")

if __name__ == "__main__":
    main()
