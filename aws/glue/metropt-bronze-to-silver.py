# Adapted from exported Glue Studio script: only deployment paths and catalog name parameterized.
import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from awsgluedq.transforms import EvaluateDataQuality
from awsglue import DynamicFrame

def sparkSqlQuery(glueContext, query, mapping, transformation_ctx) -> DynamicFrame:
    for alias, frame in mapping.items():
        frame.toDF().createOrReplaceTempView(alias)
    result = spark.sql(query)
    return DynamicFrame.fromDF(result, glueContext, transformation_ctx)
args = getResolvedOptions(sys.argv, ['JOB_NAME', 'DATA_BUCKET', 'CATALOG_DATABASE'])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# Default ruleset used by all target nodes with data quality enabled
DEFAULT_DATA_QUALITY_RULESET = """
    Rules = [
        ColumnCount > 0
    ]
"""

# Script generated for node Amazon S3
AmazonS3_node1794765391426 = glueContext.create_dynamic_frame.from_options(format_options={"quoteChar": "\"", "withHeader": True, "separator": ",", "optimizePerformance": False}, connection_type="s3", format="csv", connection_options={"paths": [f"s3://{args['DATA_BUCKET']}/bronze/metropt3.csv"], "recurse": True}, transformation_ctx="AmazonS3_node1794765391426")

# Script generated for node SQL Query
SqlQuery943 = '''
SELECT
  CAST(`timestamp` AS TIMESTAMP) AS event_ts,
  CAST(`tp2` AS DOUBLE) AS tp2,
  CAST(`tp3` AS DOUBLE) AS tp3,
  CAST(`h1` AS DOUBLE) AS h1,
  CAST(`dv_pressure` AS DOUBLE) AS dv_pressure,
  CAST(`reservoirs` AS DOUBLE) AS reservoirs,
  CAST(`oil_temperature` AS DOUBLE) AS oil_temperature,
  CAST(`motor_current` AS DOUBLE) AS motor_current,
  CAST(CAST(`comp` AS DOUBLE) AS INT) AS comp,
  CAST(CAST(`dv_eletric` AS DOUBLE) AS INT) AS dv_eletric,
  CAST(CAST(`towers` AS DOUBLE) AS INT) AS towers,
  CAST(CAST(`mpg` AS DOUBLE) AS INT) AS mpg,
  CAST(CAST(`lps` AS DOUBLE) AS INT) AS lps,
  CAST(CAST(`pressure_switch` AS DOUBLE) AS INT) AS pressure_switch,
  CAST(CAST(`oil_level` AS DOUBLE) AS INT) AS oil_level,
  CAST(CAST(`caudal_impulses` AS DOUBLE) AS INT) AS caudal_impulses,
  TO_DATE(CAST(`timestamp` AS TIMESTAMP)) AS event_date,
  DATE_FORMAT(
    CAST(`timestamp` AS TIMESTAMP), 'yyyy-MM'
  ) AS event_month
FROM myDataSource
'''
SQLQuery_node1794765981744 = sparkSqlQuery(glueContext, query = SqlQuery943, mapping = {"myDataSource":AmazonS3_node1794765391426}, transformation_ctx = "SQLQuery_node1794765981744")

# Script generated for node Amazon S3
EvaluateDataQuality().process_rows(frame=SQLQuery_node1794765981744, ruleset=DEFAULT_DATA_QUALITY_RULESET, publishing_options={"dataQualityEvaluationContext": "EvaluateDataQuality_node1794765305855", "enableDataQualityResultsPublishing": True}, additional_options={"dataQualityResultsPublishing.strategy": "BEST_EFFORT", "observations.scope": "ALL"})
AmazonS3_node1794766198327 = glueContext.getSink(path=f"s3://{args['DATA_BUCKET']}/silver/metropt/", connection_type="s3", updateBehavior="UPDATE_IN_DATABASE", partitionKeys=["event_month"], enableUpdateCatalog=True, transformation_ctx="AmazonS3_node1794766198327")
AmazonS3_node1794766198327.setCatalogInfo(catalogDatabase=args['CATALOG_DATABASE'],catalogTableName="silver_metropt")
AmazonS3_node1794766198327.setFormat("glueparquet", compression="snappy")
AmazonS3_node1794766198327.writeFrame(SQLQuery_node1794765981744)
job.commit()
