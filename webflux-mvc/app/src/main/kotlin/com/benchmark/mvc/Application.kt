package com.benchmark.mvc

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication
import org.springframework.web.bind.annotation.GetMapping
import org.springframework.web.bind.annotation.RequestMapping
import org.springframework.web.bind.annotation.RestController
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking

@SpringBootApplication
class Application

fun main(args: Array<String>) {
    runApplication<Application>(*args)
}

@RestController
@RequestMapping("/api")
class ApiController {

    // Simple endpoint - minimal processing
    @GetMapping("/simple")
    fun simple(): Map<String, String> {
        return mapOf("message" to "Hello, World!")
    }

    // I/O bound - simulates database query (50ms delay)
    // Note: Using runBlocking makes this BLOCKING despite coroutine syntax
    @GetMapping("/db-query")
    fun dbQuery(): Map<String, Any> = runBlocking {
        delay(50)  // This will BLOCK the thread despite being a coroutine delay!
        mapOf(
            "id" to 123,
            "name" to "User 123",
            "email" to "user123@example.com"
        )
    }

    // I/O bound - simulates external API call (100ms delay)
    @GetMapping("/external-api")
    fun externalApi(): Map<String, Any> = runBlocking {
        delay(100)  // Blocks the thread
        mapOf(
            "data" to "External API Response",
            "timestamp" to System.currentTimeMillis()
        )
    }

    // I/O bound - simulates multiple operations
    // Note: Without async/await, these run sequentially, blocking the thread
    @GetMapping("/combined")
    fun combined(): Map<String, Any> = runBlocking {
        // Simulating parallel operations, but in MVC this blocks
        delay(30)  // DB operation
        val dbData = mapOf("dbData" to "User data")

        delay(40)  // API operation (runs after first delay, not parallel!)
        val apiData = mapOf("apiData" to "External data")

        mapOf(
            "database" to dbData,
            "api" to apiData,
            "combined" to true
        )
    }

    // I/O bound - simulates file operations (80ms delay)
    @GetMapping("/file-read")
    fun fileRead(): Map<String, Any> = runBlocking {
        delay(80)  // Blocks the thread
        mapOf(
            "filename" to "data.txt",
            "content" to "File content here",
            "size" to 1024
        )
    }
}
