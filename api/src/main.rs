use std::{collections::HashMap, sync::Arc};
use axum::{routing::get, Router, extract::{Extension, Query}};
use reqwest::Client;
use serde::Deserialize;
use std::env::{var};

pub struct AppState {
    pub client: Client
}

#[derive(Deserialize)]
pub struct TokenResponse{
    pub access_token: String,
    pub expires_in: u64,
    pub refresh_token: String,
    pub scope: String,
    pub token_type: String
}

#[tokio::main]
async fn main() {

    let client: Client = Client::new();

    let app_state: Arc<AppState> = Arc::new(AppState { client });

    let router: Router<()> = Router::new().route("/callback", get(callback)).layer(Extension(app_state));

    let listener = tokio::net::TcpListener::bind("0.0.0.0:8000").await.unwrap();

    println!("Server is running");
    
    axum::serve(listener, router).await.unwrap();
}

async fn callback(
    Extension(state): Extension<Arc<AppState>>,
    Query(query): Query<HashMap<String, String>>
) {
    let code: Option<&String> = query.get("code");
    match code {
        Some(code) => {

            let params = [
                ("client_id", var("CLIENT_ID").expect("CLIENT_ID must be set").to_string()),
                ("client_secret", var("CLIENT_SECRET").expect("CLIENT_SECRET must be set").to_string()),
                ("redirect_uri", var("REDIRECT_URI").expect("REDIRECT_URI must be set").to_string()),
                ("grant_type", "authorization_code".to_string()),
                ("code", code.to_string()),
            ];

            let res = state.client.post("https://oauth2.googleapis.com/token").form(&params).send().await;

            match res {
                Ok(res) => {
                    let body = res.json::<TokenResponse>().await;

                    match body {
                        Ok(res) => println!("{}", res.refresh_token),
                        Err(_) => println!("Failed to extract token")
                    }
                },
                Err(_) => println!("Error returned from token endpoint")
            }
        },
        None => println!("No code recieved or failed to extract query")
    }
}