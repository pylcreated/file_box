function [phi1, phi2, phi3, phi4, H_all_ADMM] = Align(times, flag_ris_num, need_dir_graph)
    global g1 g2 g3 g4 u1 u2 u3 u4 h12 h23 h34 h13 h14 h24 Los Nx Ny

    H_all_ADMM = [];
    
    phi1 = exp(2*pi*zeros(Nx*Ny, 1)*1i);
    phi2 = exp(2*pi*zeros(Nx*Ny, 1)*1i);
    phi3 = exp(2*pi*zeros(Nx*Ny, 1)*1i);
    phi4 = exp(2*pi*zeros(Nx*Ny, 1)*1i);

    for i = 1 : times
    %% phi1
        if flag_ris_num == 1 || flag_ris_num == 2 || flag_ris_num == 3 || flag_ris_num == 4
            A = diag(g1) * h12 * diag(phi2) * h23 * diag(phi3) * h34 * diag(phi4) * u4;
            B = diag(g1) * h12 * diag(phi2) * h23 * diag(phi3) * u3;
            C = diag(g1) * h12 * diag(phi2) * h24 * diag(phi4) * u4;
            D = diag(g1) * h12 * diag(phi2) * u2;
            E = diag(g1) * h13 * diag(phi3) * h34 * diag(phi4) * u4;
            F = diag(g1) * h13 * diag(phi3) * u3;
            G = diag(g1) * h14 * diag(phi4) * u4;
            H = diag(g1) * u1;
        
            I = g2 * diag(phi2) * h23 * diag(phi3) * u3;
            J = g2 * diag(phi2) * h23 * diag(phi3) * h34 * diag(phi4) * u4;
            K = g2 * diag(phi2) * h24 * diag(phi4) * u4;
            L = g2 * diag(phi2) * u2;
            M = g3 * diag(phi3) * h34 * diag(phi4) * u4;
            N = g3 * diag(phi3) * u3;
            O = g4 * diag(phi4) * u4;
            P = Los;

            phi1 = (I + J + K + L + M + N + O + P)./(A + B + C + D + E + F + G + H);
            phi1 = phi1./abs(phi1);
%             phi1 = Q2bit(phi1);
        end
        %% phi2
        if flag_ris_num == 2 || flag_ris_num == 3 || flag_ris_num == 4
        
            A = diag(g1 * diag(phi1) * h12) * h23 * diag(phi3) * h34 * diag(phi4) * u4;
            B = diag(g1 * diag(phi1) * h12) * h23 * diag(phi3) * u3;
            C = diag(g1 * diag(phi1) * h12) * h24 * diag(phi4) * u4;
            D = diag(g1 * diag(phi1) * h12)  * u2;
            E = diag(g2) * h23 * diag(phi3) * u3;
            F = diag(g2) * h23 * diag(phi3) * h34 * diag(phi4) * u4;
            G = diag(g2) * h24 * diag(phi4) * u4;
            H = diag(g2) * u2;
        
            I = g1 * diag(phi1) * h13 * diag(phi3) * h34 * diag(phi4) * u4;
            J = g1 * diag(phi1) * h13 * diag(phi3) * u3;
            K = g1 * diag(phi1) * h14 * diag(phi4) * u4;
            L = g1 * diag(phi1) * u1;
            M = g3 * diag(phi3) * h34 * diag(phi4) * u4;
            N = g3 * diag(phi3) * u3;
            O = g4 * diag(phi4) * u4;
            P = Los;
        
            phi2 = (I + J + K + L + M + N + O + P)./(A + B + C + D + E + F + G + H);
            phi2 = phi2./abs(phi2);
%             phi2 = Q2bit(phi2);
        end
        %% phi3
        if flag_ris_num == 3 || flag_ris_num == 4
            A = diag(g1 * diag(phi1) * h12 * diag(phi2) * h23) * h34 * diag(phi4) * u4;
            B = diag(g1 * diag(phi1) * h12 * diag(phi2) * h23) * u3;
            C = diag(g1 * diag(phi1) * h13) * h34 * diag(phi4) * u4;
            D = diag(g1 * diag(phi1) * h13) * u3;
            E = diag(g2 * diag(phi2) * h23) * u3;
            F = diag(g2 * diag(phi2) * h23) * h34 * diag(phi4) * u4;
            G = diag(g3) * h34 * diag(phi4) * u4;
            H = diag(g3) * u3;
        
            I = g1 * diag(phi1) * h12 * diag(phi2) * h24 * diag(phi4) * u4;
            J = g1 * diag(phi1) * h12 * diag(phi2) * u2;
            K = g1 * diag(phi1) * h14 * diag(phi4) * u4;
            L = g1 * diag(phi1) * u1;
            M = g2 * diag(phi2) * h24 * diag(phi4) * u4;
            N = g2 * diag(phi2) * u2;
            O = g4 * diag(phi4) * u4;
            P = Los;
        
            phi3 = (I + J + K + L + M + N + O + P)./(A + B + C + D + E + F + G + H);
            phi3 = phi3./abs(phi3);
%             phi3 = Q2bit(phi3);
        end
        %% phi4
        if flag_ris_num == 4
            A = diag(g1 * diag(phi1) * h12 * diag(phi2) * h23 * diag(phi3) * h34) * u4;
            B = diag(g1 * diag(phi1) * h12 * diag(phi2) * h24) * u4;
            C = diag(g4) * u4;
            D = diag(g3 * diag(phi3) * h34) * u4;
            E = diag(g2 * diag(phi2) * h24) * u4;
            F = diag(g2 * diag(phi2) * h23 * diag(phi3) * h34) * u4;
            G = diag(g1 * diag(phi1) * h14) * u4;
            H = diag(g1 * diag(phi1) * h13 * diag(phi3) * h34) * u4;
        
            I = g1 * diag(phi1) * h12 * diag(phi2) * h23 * diag(phi3) * u3;
            J = g1 * diag(phi1) * h12 * diag(phi2) * u2;
            K = g1 * diag(phi1) * h13 * diag(phi3) * u3;
            L = g1 * diag(phi1) * u1;
            M = g2 * diag(phi2) * h23 * diag(phi3) * u3;
            N = g2 * diag(phi2) * u2;
            O = g3 * diag(phi3) * u3;
            P = Los;
        
            phi4 = (I + J + K + L + M + N + O + P)./(A + B + C + D + E + F + G + H);
            phi4 = phi4./abs(phi4);
%             phi4 = Q2bit(phi4);
        end
        %% H
        phi1 = Q2bit(phi1);
        phi2 = Q2bit(phi2);
        phi3 = Q2bit(phi3);
        phi4 = Q2bit(phi4);

        H = g1 * diag(phi1) * h12 * diag(phi2) * h23 * diag(phi3) * h34 * diag(phi4) * u4 + ...
            g1 * diag(phi1) * h12 * diag(phi2) * h23 * diag(phi3) * u3 + ...
            g1 * diag(phi1) * h12 * diag(phi2) * h24 * diag(phi4) * u4 + ...
            g1 * diag(phi1) * h12 * diag(phi2) * u2 + ...
            g1 * diag(phi1) * h13 * diag(phi3) * h34 * diag(phi4) * u4 + ...
            g1 * diag(phi1) * h13 * diag(phi3) * u3 + ...
            g1 * diag(phi1) * h14 * diag(phi4) * u4 + ...
            g1 * diag(phi1) * u1 + ...
            g2 * diag(phi2) * h23 * diag(phi3) * u3 + ...
            g2 * diag(phi2) * h23 * diag(phi3) * h34 * diag(phi4) * u4 + ...
            g2 * diag(phi2) * h24 * diag(phi4) * u4 + ...
            g2 * diag(phi2) * u2 + ...
            g3 * diag(phi3) * h34 * diag(phi4) * u4 + ...
            g3 * diag(phi3) * u3 + ...
            g4 * diag(phi4) * u4;
        
        
        H_all_ADMM = [H_all_ADMM, 20*log10(abs(H))];
    end

      if need_dir_graph == 1
        if flag_ris_num >= 1
        % 绘制 Ris1 的方向图
        Phase1 = g1 * diag(phi1);
        draw_ris_dir(0, Phase1, 12);
        end

        if flag_ris_num >= 2
        % 绘制 Ris2 的方向图
        Phase2 = g1 * diag(phi1) * h12 * diag(phi2) + ...
            g1 * diag(phi1) * h12 * diag(phi2) + ...
            g1 * diag(phi1) * h12 * diag(phi2) + ...
            g1 * diag(phi1) * h12 * diag(phi2) + ...
            g2 * diag(phi2) + ...
            g2 * diag(phi2) + ...
            g2 * diag(phi2) + ...
            g2 * diag(phi2) ;
        draw_ris_dir(0, Phase2, 13);
        end

        if flag_ris_num >= 3
        % 绘制 Ris3 的方向图
        Phase3=g1 * diag(phi1) * h12 * diag(phi2) * h23 * diag(phi3) + ...
            g1 * diag(phi1) * h12 * diag(phi2) * h23 * diag(phi3) + ...
            g1 * diag(phi1) * h13 * diag(phi3) + ...
            g1 * diag(phi1) * h13 * diag(phi3) + ...
            g2 * diag(phi2) * h23 * diag(phi3) + ...
            g2 * diag(phi2) * h23 * diag(phi3) + ...
            g3 * diag(phi3) + ...
            g3 * diag(phi3);
        draw_ris_dir(0, Phase3, 14);
        end
        
        % 绘制 Ris4 的方向图
        if flag_ris_num >= 4
        Phase4= g1 * diag(phi1) * h12 * diag(phi2) * h23 * diag(phi3) * h34 * diag(phi4) + ...
            g1 * diag(phi1) * h12 * diag(phi2) * h24 * diag(phi4) + ...
            g1 * diag(phi1) * h13 * diag(phi3) * h34 * diag(phi4) + ...
            g1 * diag(phi1) * h14 * diag(phi4) + ...
            g2 * diag(phi2) * h23 * diag(phi3) * h34 * diag(phi4) + ...
            g2 * diag(phi2) * h24 * diag(phi4) + ...
            g3 * diag(phi3) * h34 * diag(phi4) + ...
            g4 * diag(phi4);
        draw_ris_dir(0, Phase4, 15);
        end
    end
end