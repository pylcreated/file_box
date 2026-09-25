function [g1, g2, g3, g4,...
          u1, u2, u3, u4, ...
          h12, h13, h14, h23, h24, h34, ...
          Los] = ccal_channel_4_Ris(K_dB_channel, K_dB_Los, ...
                                    N_g1, N_g2, N_g3, N_g4, ...
                                    N_u1, N_u2, N_u3, N_u4, ...
                                    N_h12, N_h13, N_h14, N_h23, N_h24, N_h34,...
                                    N_Los, flag) 
    global BB;
    ["BB = " BB];
    global dis_g1
    global dis_g2
    global dis_g3
    global dis_g4
    global dis_h12
    global dis_h23
    global dis_h34
    global dis_h13
    global dis_h14
    global dis_h24
    global dis_u1
    global dis_u2
    global dis_u3
    global dis_u4
    global dis_Los
%     global MTS_ele_num;
    global Nx
    global Ny

    if flag == 1
        g1 = rreshape(rice_matrix(cal_g1(N_g1), dis_g1, K_dB_channel, Nx, Nx), 1, Nx*Ny); 
        g2 = rreshape(rice_matrix(cal_g2(N_g2), dis_g2, K_dB_channel, Nx, Nx), 1, Nx*Ny); 
        g3 = rreshape(rice_matrix(cal_g3(N_g3), dis_g3, K_dB_channel, Nx, Nx), 1, Nx*Ny);
        g4 = rreshape(rice_matrix(cal_g4(N_g4), dis_g4, K_dB_channel, Nx, Nx), 1, Nx*Ny);
        u1 = rreshape(rice_matrix(cal_u1(N_u1), dis_u1, K_dB_channel, Nx, Nx), Nx*Ny, 1); 
        u2 = rreshape(rice_matrix(cal_u2(N_u2), dis_u2, K_dB_channel, Nx, Nx), Nx*Ny, 1);
        u3 = rreshape(rice_matrix(cal_u3(N_u3), dis_u3, K_dB_channel, Nx, Nx), Nx*Ny, 1); 
        u4 = rreshape(rice_matrix(cal_u4(N_u4), dis_u4, K_dB_channel, Nx, Nx), Nx*Ny, 1); 
        h12 = rice_matrix(cal_h12(N_h12), dis_h12, K_dB_channel, Nx*Ny,Nx*Ny);
        h13 = rice_matrix(cal_h13(N_h13), dis_h13, K_dB_channel, Nx*Ny,Nx*Ny);
        h14 = rice_matrix(cal_h14(N_h14), dis_h14, K_dB_channel, Nx*Ny,Nx*Ny);
        h23 = rice_matrix(cal_h23(N_h23), dis_h23, K_dB_channel, Nx*Ny,Nx*Ny);
        h24 = rice_matrix(cal_h24(N_h24), dis_h24, K_dB_channel, Nx*Ny,Nx*Ny);
        h34 = rice_matrix(cal_h34(N_h34), dis_h34, K_dB_channel, Nx*Ny,Nx*Ny);
        Los = rice_matrix(cal_Los(N_Los), dis_Los, K_dB_Los, 1 ,1);
    end

    if flag == 2
        g1 = rreshape(cal_g1(2), 1, Nx*Ny); 
        g2 = rreshape(cal_g2(2), 1, Nx*Ny);
        g3 = rreshape(cal_g3(2), 1, Nx*Ny); 
        g4 = rreshape(cal_g4(2), 1, Nx*Ny); 
        u1 = rreshape(cal_u1(2), Nx*Ny, 1); 
        u2 = rreshape(cal_u2(2), Nx*Ny, 1);
        u3 = rreshape(cal_u3(2), Nx*Ny, 1); 
        u4 = rreshape(cal_u4(2), Nx*Ny, 1); 
        h12 = cal_h12(2);
        h13 = cal_h13(2);
        h14 = cal_h14(2);
        h23 = cal_h23(2);
        h24 = cal_h24(2);
        h34 = cal_h34(2);
        Los = cal_Los(2);
    end

   
    if isnan(g1)
        g1=zeros(size(g1,1),size(g1,2));
    end
     if isnan(g2)
        g2=zeros(size(g2,1),size(g2,2));
     end
     if isnan(g3)
        g3=zeros(size(g3,1),size(g3,2));
    end
     if isnan(g4)
        g4=zeros(size(g4,1),size(g4,2));
     end
    if isnan(h12)
        h12=zeros(size(h12,1),size(h12,2));
    end
    if isnan(h13)
        h13=zeros(size(h13,1),size(h13,2));
    end
    if isnan(h14)
        h14=zeros(size(h14,1),size(h14,2));
    end
    if isnan(h23)
        h23=zeros(size(h23,1),size(h23,2));
    end
    if isnan(h24)
        h24=zeros(size(h24,1),size(h24,2));
    end
    if isnan(h34)
        h34=zeros(size(h34,1),size(h34,2));
    end
    if isnan(u1)
        u1=zeros(size(u1,1),size(u1,2));
    end
    if isnan(u2)
        u2=zeros(size(u2,1),size(u2,2));
    end
    if isnan(u3)
        u3=zeros(size(u3,1),size(u3,2));
    end
    if isnan(u4)
        u4=zeros(size(u4,1),size(u4,2));
    end
end

%% 计算信道 h12
function channel = cal_h12(K)
    global  cor_z;
    global  cor_ris1_x;
    global  cor_ris1_y;
    global  cor_ris1_z;
    global  cor_ris2_x;
    global  cor_ris2_y;
    global  cor_ris2_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_h12;
    global Nx
    global Ny    
    dis = rand(Nx*Ny, Nx*Ny);
    ["BB = " BB];

    for i = 1 : Nx*Ny
        for j = 1 : Nx*Ny
            ris1_x = cor_ris1_x(mod(i, Nx) + 1);
            ris1_y = cor_ris1_y(mod(i, Nx) + 1);
            ris1_z = cor_ris1_z(floor(i / 17) +  1);
            % ris1_z = cor_z(floor(i / 17) +  1);
    
            ris2_x = cor_ris2_x(mod(j, Nx) + 1);
            ris2_y = cor_ris2_y(mod(j, Nx) + 1);
            ris2_z = cor_ris2_z(floor(j / 17) +  1);
            % ris2_z = cor_z(floor(j / 17) +  1);
    
            dis(i, j) = sqrt((ris1_x - ris2_x)^2 + (ris1_y - ris2_y)^2 + (ris1_z - ris2_z)^2);
        end
    end
    
    dis_h12 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_h12 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 h13
function channel = cal_h13(K)
    global  cor_z;
    global  cor_ris1_x;
    global  cor_ris1_y;
    global  cor_ris1_z;
    global  cor_ris3_x;
    global  cor_ris3_y;
    global  cor_ris3_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_h13;
    global Nx
    global Ny    
    dis = rand(Nx*Ny, Nx*Ny);
    ["BB = " BB];

    for i = 1 : Nx*Ny
        for j = 1 : Nx*Ny
            ris1_x = cor_ris1_x(mod(i, Nx) + 1);
            ris1_y = cor_ris1_y(mod(i, Nx) + 1);
            ris1_z = cor_ris1_z(floor(i / 17) +  1);
            % ris1_z = cor_z(floor(i / 17) +  1);
    
            ris3_x = cor_ris3_x(mod(j, Nx) + 1);
            ris3_y = cor_ris3_y(mod(j, Nx) + 1);
            ris3_z = cor_ris3_z(floor(j / 17) +  1);
            % ris3_z = cor_z(floor(j / 17) +  1);
    
            dis(i, j) = sqrt((ris1_x - ris3_x)^2 + (ris1_y - ris3_y)^2 + (ris1_z - ris3_z)^2);
        end
    end
    
    dis_h13 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_h13 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 h14
function channel = cal_h14(K)
    global  cor_z;
    global  cor_ris1_x;
    global  cor_ris1_y;
    global  cor_ris1_z;
    global  cor_ris4_x;
    global  cor_ris4_y;
    global  cor_ris4_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_h14;
    global Nx
    global Ny
    
    dis = rand(Nx*Ny, Nx*Ny);
    ["BB = " BB];

    for i = 1 : Nx*Ny
        for j = 1 : Nx*Ny
            ris1_x = cor_ris1_x(mod(i, Nx) + 1);
            ris1_y = cor_ris1_y(mod(i, Nx) + 1);
            ris1_z = cor_ris1_z(floor(i / 17) +  1);
            % ris1_z = cor_z(floor(i / 17) +  1);
    
            ris4_x = cor_ris4_x(mod(j, Nx) + 1);
            ris4_y = cor_ris4_y(mod(j, Nx) + 1);
            ris4_z = cor_ris4_z(floor(j / 17) +  1);
            % ris4_z = cor_z(floor(j / 17) +  1);
    
            dis(i, j) = sqrt((ris1_x - ris4_x)^2 + (ris1_y - ris4_y)^2 + (ris1_z - ris4_z)^2);
        end
    end
    
    dis_h14 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_h14 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 h23
function channel = cal_h23(K)
    global  cor_z;
    global  cor_ris2_x;
    global  cor_ris2_y;
    global  cor_ris2_z;
    global  cor_ris3_x;
    global  cor_ris3_y;
    global  cor_ris3_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_h23;
    global Nx
    global Ny
    
    dis = rand(Nx*Ny, Nx*Ny);
    ["BB = " BB];

    for i = 1 : Nx*Ny
        for j = 1 : Nx*Ny
            ris2_x = cor_ris2_x(mod(i, Nx) + 1);
            ris2_y = cor_ris2_y(mod(i, Nx) + 1);
            ris2_z = cor_ris2_z(floor(i / 17) +  1);
            % ris2_z = cor_z(floor(i / 17) +  1);
    
            ris3_x = cor_ris3_x(mod(j, Nx) + 1);
            ris3_y = cor_ris3_y(mod(j, Nx) + 1);
            ris3_z = cor_ris3_z(floor(j / 17) +  1);
            % ris3_z = cor_z(floor(j / 17) +  1);
    
            dis(i, j) = sqrt((ris2_x - ris3_x)^2 + (ris2_y - ris3_y)^2 + (ris2_z - ris3_z)^2);
        end
    end
    
    dis_h23 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_h23 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 h24
function channel = cal_h24(K)
    global  cor_z;
    global  cor_ris2_x;
    global  cor_ris2_y;
    global  cor_ris2_z;
    global  cor_ris4_x;
    global  cor_ris4_y;
    global  cor_ris4_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_h24;
     global Nx
    global Ny
    
    dis = rand(Nx*Ny, Nx*Ny);
    ["BB = " BB];

    for i = 1 : Nx*Ny
        for j = 1 : Nx*Ny
            ris2_x = cor_ris2_x(mod(i, Nx) + 1);
            ris2_y = cor_ris2_y(mod(i, Nx) + 1);
            ris2_z = cor_ris2_z(floor(i / 17) +  1);
            % ris2_z = cor_z(floor(i / 17) +  1);
    
            ris4_x = cor_ris4_x(mod(j, Nx) + 1);
            ris4_y = cor_ris4_y(mod(j, Nx) + 1);
            ris4_z = cor_ris4_z(floor(j / 17) +  1);
            % ris4_z = cor_z(floor(j / 17) +  1);
    
            dis(i, j) = sqrt((ris2_x - ris4_x)^2 + (ris2_y - ris4_y)^2 + (ris2_z - ris4_z)^2);
        end
    end
    
    dis_h24 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_h24 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 h34
function channel = cal_h34(K)
    global  cor_z;
    global  cor_ris3_x;
    global  cor_ris3_y;
    global  cor_ris3_z;
    global  cor_ris4_x;
    global  cor_ris4_y;
    global  cor_ris4_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_h34;
     global Nx
    global Ny
    
    dis = rand(Nx*Ny, Nx*Ny);
    ["BB = " BB];

    for i = 1 : Nx*Ny
        for j = 1 : Nx*Ny
            ris3_x = cor_ris3_x(mod(i, Nx) + 1);
            ris3_y = cor_ris3_y(mod(i, Nx) + 1);
            ris3_z = cor_ris3_z(floor(i / 17) +  1);
            % ris3_z = cor_z(floor(i / 17) +  1);
    
            ris4_x = cor_ris4_x(mod(j, Nx) + 1);
            ris4_y = cor_ris4_y(mod(j, Nx) + 1);
            ris4_z = cor_ris4_z(floor(j / 17) +  1);
            % ris4_z = cor_z(floor(j / 17) +  1);
    
            dis(i, j) = sqrt((ris3_x - ris4_x)^2 + (ris3_y - ris4_y)^2 + (ris3_z - ris4_z)^2);
        end
    end
    
    dis_h34 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_h34 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 u4
function channel = cal_u4(K)
    global  cor_z;
    global  cor_ris4_x;
    global  cor_ris4_y;
    global  cor_ris4_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_u4;
    global Nx
    global Ny
    
    dis = rand(Nx, Nx);
    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris4_x(j) - Rx(1))^2 + (cor_ris4_y(j) - Rx(2))^2 + (cor_ris4_z(i) - Rx(3))^2);
            % dis(i, j) = sqrt((cor_ris4_x(j) - Rx(1))^2 + (cor_ris4_y(j) - Rx(2))^2 + (cor_z(i) - Rx(3))^2);
        end
    end
    
    dis_u4 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_u4 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 u3
function channel = cal_u3(K)
    global  cor_z;
    global  cor_ris3_x;
    global  cor_ris3_y;
    global  cor_ris3_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_u3;
    global Nx
    global Ny
    
    dis = rand(Nx, Nx);
    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris3_x(j) - Rx(1))^2 + (cor_ris3_y(j) - Rx(2))^2 + (cor_ris3_z(i) - Rx(3))^2);
            % dis(i, j) = sqrt((cor_ris3_x(j) - Rx(1))^2 + (cor_ris3_y(j) - Rx(2))^2 + (cor_z(i) - Rx(3))^2);
        end
    end
    
    dis_u3 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_u3 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 u2
function channel = cal_u2(K)
    global  cor_z;
    global  cor_ris2_x;
    global  cor_ris2_y;
    global  cor_ris2_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_u2;
    global Nx
    global Ny
    
    dis = rand(Nx, Nx);
    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris2_x(j) - Rx(1))^2 + (cor_ris2_y(j) - Rx(2))^2 + (cor_ris2_z(i) - Rx(3))^2);
            % dis(i, j) = sqrt((cor_ris2_x(j) - Rx(1))^2 + (cor_ris2_y(j) - Rx(2))^2 + (cor_z(i) - Rx(3))^2);
        end
    end
    
    dis_u2 = sqrt(BB) ./ (dis.^ (K / 2));
    channel =  dis_u2 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 u1
function channel = cal_u1(K)
    global  cor_z;
    global  cor_ris1_x;
    global  cor_ris1_y;
    global  cor_ris1_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_u1;
    global Nx
    global Ny
    
    dis = rand(Nx, Nx);

    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris1_x(j) - Rx(1))^2 + (cor_ris1_y(j) - Rx(2))^2 + (cor_ris1_z(i) - Rx(3))^2);
            % dis(i, j) = sqrt((cor_ris1_x(j) - Rx(1))^2 + (cor_ris1_y(j) - Rx(2))^2 + (cor_z(i) - Rx(3))^2);
        end
    end
    
    dis_u1 = sqrt(BB) ./ (dis.^ (K / 2));
    channel = dis_u1 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 g1
function channel = cal_g1(K)
    global  cor_z;
    global  cor_ris1_x;
    global  cor_ris1_y;
    global  cor_ris1_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_g1;
     global Nx
    global Ny
    
    dis = rand(Nx, Nx);
    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris1_x(j) - Tx(1))^2 + (cor_ris1_y(j) - Tx(2))^2 + (cor_ris1_z(i) - Tx(3))^2);
            % dis(i, j) = sqrt((cor_ris1_x(j) - Tx(1))^2 + (cor_ris1_y(j) - Tx(2))^2 + (cor_z(i) - Tx(3))^2);
        end
    end
    
    dis_g1 = sqrt(BB) ./ (dis.^ (K / 2));
    channel = dis_g1 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 g2
function channel = cal_g2(K)
    global  cor_z;
    global  cor_ris2_x;
    global  cor_ris2_y;
    global  cor_ris2_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_g2;
      global Nx
    global Ny
    
    dis = rand(Nx, Nx);
    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris2_x(j) - Tx(1))^2 + (cor_ris2_y(j) - Tx(2))^2 + (cor_ris2_z(i) - Tx(3))^2);
            % dis(i, j) = sqrt((cor_ris2_x(j) - Tx(1))^2 + (cor_ris2_y(j) - Tx(2))^2 + (cor_z(i) - Tx(3))^2);
        end
    end
    
    dis_g2 = sqrt(BB) ./ (dis.^ (K / 2));
    channel = dis_g2 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 g3
function channel = cal_g3(K)
    global  cor_z;
    global  cor_ris3_x;
    global  cor_ris3_y;
    global  cor_ris3_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_g3;
      global Nx
    global Ny
    
    dis = rand(Nx, Nx);
    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris3_x(j) - Tx(1))^2 + (cor_ris3_y(j) - Tx(2))^2 + (cor_ris3_z(i) - Tx(3))^2);
            % dis(i, j) = sqrt((cor_ris3_x(j) - Tx(1))^2 + (cor_ris3_y(j) - Tx(2))^2 + (cor_z(i) - Tx(3))^2);
        end
    end
    
    dis_g3 = sqrt(BB) ./ (dis.^ (K / 2));
    channel = dis_g3 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 g4
function channel = cal_g4(K)
    global  cor_z;
    global  cor_ris4_x;
    global  cor_ris4_y;
    global  cor_ris4_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_g4;
       global Nx
    global Ny
    
    dis = rand(Nx, Nx);
    ["BB = " BB];
    for i = 1 : Nx
        for j = 1 : Nx
            dis(i, j) = sqrt((cor_ris4_x(j) - Tx(1))^2 + (cor_ris4_y(j) - Tx(2))^2 + (cor_ris4_z(i) - Tx(3))^2);
             % dis(i, j) = sqrt((cor_ris4_x(j) - Tx(1))^2 + (cor_ris4_y(j) - Tx(2))^2 + (cor_z(i) - Tx(3))^2);
        end
    end
    
    dis_g4 = sqrt(BB) ./ (dis.^ (K / 2));
    channel = dis_g4 .* exp(1i * 2 * pi * dis / lambda);
end

%% 计算信道 Los
function channel = cal_Los(K)
    global  cor_z;
    global Tx;
    global Rx;
    global f;
    global c;
    global lambda;
    global BB;
    global temp;
    global dis_Los;
   
    dis = sqrt((Tx(1) - Rx(1))^2 + (Tx(2) - Rx(2))^2 + (Tx(3) - Rx(3))^2);

    dis_Los = sqrt(BB) ./ (dis.^ (K / 2));
    channel = dis_Los .* exp(1i * 2 * pi * dis / lambda);
end