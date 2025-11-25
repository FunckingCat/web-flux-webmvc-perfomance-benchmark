package com.benchmark.tomcat

import org.springframework.boot.autoconfigure.SpringBootApplication
import org.springframework.boot.runApplication
import org.springframework.context.annotation.Bean
import org.springframework.context.annotation.Configuration
import org.springframework.web.reactive.function.server.RouterFunction
import org.springframework.web.reactive.function.server.ServerResponse
import org.springframework.web.reactive.function.server.bodyValueAndAwait
import org.springframework.web.reactive.function.server.coRouter
import kotlinx.coroutines.delay
import kotlinx.coroutines.reactor.awaitSingle
import reactor.core.publisher.Mono
import java.time.Duration

@SpringBootApplication
class Application

fun main(args: Array<String>) {
    runApplication<Application>(*args)
}

@Configuration
class RouterConfig {

    @Bean
    fun routes(): RouterFunction<ServerResponse> = coRouter {

        // Simple endpoint - minimal processing
        GET("/api/simple") {
            ServerResponse.ok().bodyValueAndAwait(mapOf("message" to "Hello, World!"))
        }

        // I/O bound - simulates database query (50ms delay)
        GET("/api/db-query") {
            delay(50)
            ServerResponse.ok().bodyValueAndAwait(
                mapOf(
                    "id" to 123,
                    "name" to "User 123",
                    "email" to "user123@example.com"
                )
            )
        }

        // I/O bound - simulates external API call (100ms delay)
        GET("/api/external-api") {
            delay(100)
            ServerResponse.ok().bodyValueAndAwait(
                mapOf(
                    "data" to "External API Response",
                    "timestamp" to System.currentTimeMillis()
                )
            )
        }

        // I/O bound - simulates multiple async operations
        GET("/api/combined") {
            val dbResult = Mono.delay(Duration.ofMillis(30))
                .map { mapOf("dbData" to "User data") }

            val apiResult = Mono.delay(Duration.ofMillis(40))
                .map { mapOf("apiData" to "External data") }

            val results = Mono.zip(dbResult, apiResult)
                .map { tuple ->
                    mapOf(
                        "database" to tuple.t1,
                        "api" to tuple.t2,
                        "combined" to true
                    )
                }
                .awaitSingle()

            ServerResponse.ok().bodyValueAndAwait(results)
        }

        // I/O bound - simulates file operations (80ms delay)
        GET("/api/file-read") {
            delay(80)
            ServerResponse.ok().bodyValueAndAwait(
                mapOf(
                    "filename" to "data.txt",
                    "content" to "File content here",
                    "size" to 1024
                )
            )
        }
    }
}
