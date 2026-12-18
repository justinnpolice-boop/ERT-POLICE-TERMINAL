package com.nexus.fieldterminal.database

import android.content.Context
import androidx.room.*

@Entity(tableName = "institutions", indices = [Index(value = ["name", "latitude", "longitude"], unique = true)])
data class Institution(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val name: String, val category: String, val address: String,
    val latitude: Double, val longitude: Double, val source: String, val updatedAt: Long
)

@Entity(tableName = "gps_history")
data class GpsPoint(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val latitude: Double, val longitude: Double,
    val speed: Float?, val altitude: Double?, val accuracy: Float?, val timestamp: Long
)

@Entity(tableName = "system_logs")
data class LogRow(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val module: String, val level: String, val message: String, val timestamp: Long
)

@Dao
interface ErtDao {
    @Insert(onConflict = OnConflictStrategy.IGNORE) suspend fun insertInstitution(i: Institution): Long
    @Query("SELECT COUNT(*) FROM institutions") suspend fun countInstitutions(): Int
    @Insert suspend fun insertGps(p: GpsPoint)
    @Query("SELECT COUNT(*) FROM gps_history") suspend fun countGps(): Int
    @Query("DELETE FROM gps_history") suspend fun clearGps()
    @Query("SELECT * FROM institutions ORDER BY name") suspend fun allInstitutions(): List<Institution>
    @Query("DELETE FROM institutions") suspend fun clearInstitutions()
    @Insert suspend fun insertLog(l: LogRow)
}

@Database(entities = [Institution::class, GpsPoint::class, LogRow::class], version = 1, exportSchema = false)
abstract class ErtDb : RoomDatabase() {
    abstract fun dao(): ErtDao

    companion object {
        @Volatile private var inst: ErtDb? = null
        fun get(c: Context): ErtDb = inst ?: synchronized(this) {
            inst ?: Room.databaseBuilder(c.applicationContext, ErtDb::class.java, "ert.db").build().also { inst = it }
        }
    }
}
