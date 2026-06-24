export interface HotelSignupRequest {
  name: string;
  email: string;
  password: string;
  city: string;
}

export interface HotelLoginRequest {
  email: string;
  password: string;
}

export interface Hotel {
  id: string;
  name: string;
  email: string;
  city: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  hotel: Hotel;
}
