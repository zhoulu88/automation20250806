import pymysql
import pymongo
import redis
from typing import Dict, Any, List, Optional
from utils.logger import logger
from utils.config_manager import config_manager


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self):
        self.mysql_conn = None
        self.mongo_client = None
        self.redis_client = None
    
    def connect_mysql(self) -> bool:
        """连接MySQL数据库"""
        try:
            mysql_config = config_manager.get_database_config("mysql")
            self.mysql_conn = pymysql.connect(
                host=mysql_config.get("host", "localhost"),
                port=mysql_config.get("port", 3306),
                user=mysql_config.get("user", "root"),
                password=mysql_config.get("password", ""),
                database=mysql_config.get("database", "test_db"),
                charset="utf8mb4"
            )
            logger.info("MySQL数据库连接成功")
            return True
        except Exception as e:
            logger.error(f"MySQL数据库连接失败: {e}")
            return False
    
    def connect_mongodb(self) -> bool:
        """连接MongoDB数据库"""
        try:
            mongo_config = config_manager.get_database_config("mongodb")
            self.mongo_client = pymongo.MongoClient(
                host=mongo_config.get("host", "localhost"),
                port=mongo_config.get("port", 27017)
            )
            self.mongo_db = self.mongo_client[mongo_config.get("database", "test_db")]
            logger.info("MongoDB数据库连接成功")
            return True
        except Exception as e:
            logger.error(f"MongoDB数据库连接失败: {e}")
            return False
    
    def connect_redis(self) -> bool:
        """连接Redis数据库"""
        try:
            redis_config = config_manager.get_database_config("redis")
            self.redis_client = redis.Redis(
                host=redis_config.get("host", "localhost"),
                port=redis_config.get("port", 6379),
                password=redis_config.get("password", ""),
                decode_responses=True
            )
            logger.info("Redis数据库连接成功")
            return True
        except Exception as e:
            logger.error(f"Redis数据库连接失败: {e}")
            return False
    
    def mysql_query(self, sql: str, params: tuple = None) -> List[Dict[str, Any]]:
        """MySQL查询"""
        try:
            if not self.mysql_conn:
                self.connect_mysql()
            
            cursor = self.mysql_conn.cursor(pymysql.cursors.DictCursor)
            cursor.execute(sql, params)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Exception as e:
            logger.error(f"MySQL查询失败: {e}")
            return []
    
    def mysql_execute(self, sql: str, params: tuple = None) -> bool:
        """MySQL执行"""
        try:
            if not self.mysql_conn:
                self.connect_mysql()
            
            cursor = self.mysql_conn.cursor()
            cursor.execute(sql, params)
            self.mysql_conn.commit()
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"MySQL执行失败: {e}")
            return False
    
    def mongo_query(self, collection: str, query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """MongoDB查询"""
        try:
            if not self.mongo_client:
                self.connect_mongodb()
            
            result = list(self.mongo_db[collection].find(query))
            return result
        except Exception as e:
            logger.error(f"MongoDB查询失败: {e}")
            return []
    
    def mongo_insert(self, collection: str, data: Dict[str, Any]) -> bool:
        """MongoDB插入"""
        try:
            if not self.mongo_client:
                self.connect_mongodb()
            
            self.mongo_db[collection].insert_one(data)
            return True
        except Exception as e:
            logger.error(f"MongoDB插入失败: {e}")
            return False
    
    def redis_get(self, key: str) -> Optional[str]:
        """Redis获取"""
        try:
            if not self.redis_client:
                self.connect_redis()
            
            return self.redis_client.get(key)
        except Exception as e:
            logger.error(f"Redis获取失败: {e}")
            return None
    
    def redis_set(self, key: str, value: str, expire: int = None) -> bool:
        """Redis设置"""
        try:
            if not self.redis_client:
                self.connect_redis()
            
            self.redis_client.set(key, value, ex=expire)
            return True
        except Exception as e:
            logger.error(f"Redis设置失败: {e}")
            return False
    
    def close_connections(self):
        """关闭所有数据库连接"""
        if self.mysql_conn:
            self.mysql_conn.close()
        if self.mongo_client:
            self.mongo_client.close()
        if self.redis_client:
            self.redis_client.close()
        logger.info("所有数据库连接已关闭")


# 全局数据库管理器实例
db_manager = DatabaseManager() 