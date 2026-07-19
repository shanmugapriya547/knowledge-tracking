import torch
import torch.nn as nn

class DKTModel(nn.Module):
    def __init__(self, num_skills, embed_dim=64, hidden_dim=128, lstm_layers=1, dropout=0.2):
        super(DKTModel, self).__init__()
        self.hidden_dim = hidden_dim
        self.num_skills = num_skills
        
        # Skill embedding
        self.skill_embed = nn.Embedding(num_skills, embed_dim)
        
        # The LSTM takes the skill embedding + 4 continuous features
        # (correctness_t-1, attendance_t, study_time_t, difficulty_t)
        # So input size is embed_dim + 4
        self.lstm = nn.LSTM(
            input_size=embed_dim + 4,
            hidden_size=hidden_dim,
            num_layers=lstm_layers,
            batch_first=True,
            dropout=dropout if lstm_layers > 1 else 0
        )
        
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, skills, features):
        """
        skills: (batch_size, seq_len)
        features: (batch_size, seq_len, 4)
        """
        # Embed skills: (batch_size, seq_len, embed_dim)
        skill_emb = self.skill_embed(skills)
        
        # Concatenate with continuous features
        # x shape: (batch_size, seq_len, embed_dim + 4)
        x = torch.cat([skill_emb, features], dim=2)
        
        # Pass through LSTM
        lstm_out, _ = self.lstm(x)
        
        # Pass through fully connected layer
        out = self.fc(self.dropout(lstm_out))
        
        # Squeeze the last dimension and apply sigmoid
        out = self.sigmoid(out.squeeze(-1))
        
        return out
