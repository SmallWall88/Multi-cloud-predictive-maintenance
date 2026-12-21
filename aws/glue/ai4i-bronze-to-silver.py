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
AmazonS3_node1794765391426 = glueContext.create_dynamic_frame.from_options(format_options={"quoteChar": "\"", "withHeader": True, "separator": ",", "optimizePerformance": False}, connection_type="s3", format="csv", connection_options={"paths": [f"s3://{args['DATA_BUCKET']}/bronze/ai4i2020.csv"], "recurse": True}, transformation_ctx="AmazonS3_node1794765391426")

# Script generated for node SQL Query
SqlQuery907 = '''
SELECT
  CAST(`udi` AS INT) AS udi,
  `product id` AS product_id,
  `type` AS quality_type,
  CAST(`air temperature [k]` AS DOUBLE) AS air_temp_k,
  CAST(`process temperature [k]` AS DOUBLE) AS process_temp_k,
  CAST(`rotational speed [rpm]` AS INT) AS rotational_speed_rpm,
  CAST(`torque [nm]` AS DOUBLE) AS torque_nm,
  CAST(`tool wear [min]` AS INT) AS tool_wear_min,
  CAST(`machine failure` AS INT) AS machine_failure,
  CAST(`twf` AS INT) AS twf,
  CAST(`hdf` AS INT) AS hdf,
  CAST(`pwf` AS INT) AS pwf,
  CAST(`osf` AS INT) AS osf,
  CAST(`rnf` AS INT) AS rnf,
  CAST(`process temperature [k]` AS DOUBLE)
    - CAST(`air temperature [k]` AS DOUBLE) AS temp_delta_k,
  CAST(`torque [nm]` AS DOUBLE)
    * CAST(`rotational speed [rpm]` AS DOUBLE)
    * 2 * PI() / 60 AS power_w
FROM myDataSource
'''
SQLQuery_node1794765981744 = sparkSqlQuery(glueContext, query = SqlQuery907, mapping = {"myDataSource":AmazonS3_node1794765391426}, transformation_ctx = "SQLQuery_node1794765981744")

# Script generated for node Amazon S3
EvaluateDataQuality().process_rows(frame=SQLQuery_node1794765981744, ruleset=DEFAULT_DATA_QUALITY_RULESET, publishing_options={"dataQualityEvaluationContext": "EvaluateDataQuality_node1794765305855", "enableDataQualityResultsPublishing": True}, additional_options={"dataQualityResultsPublishing.strategy": "BEST_EFFORT", "observations.scope": "ALL"})
AmazonS3_node1794766198327 = glueContext.getSink(path=f"s3://{args['DATA_BUCKET']}/silver/ai4i/", connection_type="s3", updateBehavior="UPDATE_IN_DATABASE", partitionKeys=[], enableUpdateCatalog=True, transformation_ctx="AmazonS3_node1794766198327")
AmazonS3_node1794766198327.setCatalogInfo(catalogDatabase=args['CATALOG_DATABASE'],catalogTableName="silver_ai4i")
AmazonS3_node1794766198327.setFormat("glueparquet", compression="snappy")
AmazonS3_node1794766198327.writeFrame(SQLQuery_node1794765981744)
job.commit()
