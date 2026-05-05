package org.briarproject.mailbox.core.setup

import io.ktor.client.request.put
import io.ktor.http.HttpStatusCode
import kotlinx.coroutines.async
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.runBlocking
import org.briarproject.mailbox.core.server.IntegrationTest
import org.junit.jupiter.api.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertNull

/**
 * Security-oriented: documents behaviour when two clients race [PUT /setup] with the same setup token.
 * Expect exactly one pairing success and invalidated setup thereafter.
 */
class SetupConcurrencyIntegrationTest : IntegrationTest() {

    @Test
    fun `parallel PUT setup with identical token yields single success`() = runBlocking {
        setupManager.setToken(token, null)

        lateinit var statusA: HttpStatusCode
        lateinit var statusB: HttpStatusCode
        coroutineScope {
            val a = async {
                httpClient.put("$baseUrl/setup") {
                    authenticateWithToken(token)
                }.status
            }
            val b = async {
                httpClient.put("$baseUrl/setup") {
                    authenticateWithToken(token)
                }.status
            }
            statusA = a.await()
            statusB = b.await()
        }

        val statuses = listOf(statusA, statusB)
        assertEquals(1, statuses.count { it == HttpStatusCode.Created }, "Expected one 201: $statuses")
        assertEquals(1, statuses.count { it == HttpStatusCode.Unauthorized }, "Expected one 401: $statuses")

        db.read { txn ->
            assertNull(setupManager.getSetupToken(txn))
            assertNotNull(setupManager.getOwnerToken(txn))
        }

        assertEquals(
            HttpStatusCode.Unauthorized,
            httpClient.put("$baseUrl/setup") {
                authenticateWithToken(token)
            }.status,
        )
    }
}
